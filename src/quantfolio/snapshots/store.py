"""Immutable, content-addressed data snapshots.

A snapshot is a directory named by the sha256 of its canonical content
(deterministic JSON serialization of every frame plus core metadata — NOT
the parquet bytes, which are not guaranteed byte-stable across pyarrow
versions). Files are written once, made read-only, and never overwritten:
re-fetching identical data reuses the existing snapshot; conflicting
content under an existing ID raises.
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd
import structlog

from quantfolio.providers.base import DailyBars, ProviderMeta

log = structlog.get_logger(__name__)

_MANIFEST = "manifest.json"


class SnapshotImmutabilityError(RuntimeError):
    """Content conflict for an existing snapshot ID, or mutation attempt."""


@dataclass(frozen=True)
class SnapshotManifest:
    snapshot_id: str
    provider: str
    provider_detail: str
    symbols: list[str]
    requested_start: str
    requested_end: str
    actual_start: str | None
    actual_end: str | None
    retrieval_ts_utc: str
    timezone: str
    adjustment_mode: str
    row_counts: dict[str, int]
    schema: dict[str, list[str]]
    file_hashes: dict[str, str]
    missing_session_summary: dict[str, int]
    corporate_action_summary: dict[str, dict[str, int]]
    validation_status: str  # "unvalidated" | "pass" | "warn" | "fail"
    config_hash: str
    code_version: str
    per_symbol_meta: dict[str, dict[str, Any]] = field(default_factory=dict)


def _canonical_frame_json(df: pd.DataFrame | pd.Series) -> str:
    """Deterministic serialization of a frame for content hashing."""
    if isinstance(df, pd.Series):
        df = df.to_frame(name="value")
    out = df.copy()
    out.index = pd.DatetimeIndex(out.index).strftime("%Y-%m-%d")
    payload = {
        "index": list(out.index),
        "columns": list(map(str, out.columns)),
        "data": json.loads(out.to_json(orient="values", double_precision=12)),
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def compute_snapshot_id(data: dict[str, DailyBars]) -> str:
    """sha256 over provider identity + canonical content of every frame."""
    h = hashlib.sha256()
    for sym in sorted(data):
        d = data[sym]
        h.update(sym.encode())
        h.update(d.meta.provider.encode())
        h.update(d.meta.adjustment_mode.encode())
        h.update(_canonical_frame_json(d.bars).encode())
        h.update(_canonical_frame_json(d.dividends).encode())
        h.update(_canonical_frame_json(d.splits).encode())
    return h.hexdigest()


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_readonly(path: Path) -> None:
    path.chmod(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)


class SnapshotStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def path_for(self, snapshot_id: str) -> Path:
        return self.root / snapshot_id

    def exists(self, snapshot_id: str) -> bool:
        return (self.path_for(snapshot_id) / _MANIFEST).is_file()

    def list_snapshots(self) -> list[str]:
        return sorted(p.name for p in self.root.iterdir() if (p / _MANIFEST).is_file())

    def save(
        self,
        data: dict[str, DailyBars],
        *,
        missing_session_summary: dict[str, int] | None = None,
        config_hash: str = "",
        code_version: str = "",
    ) -> str:
        """Persist a fetched universe; returns the snapshot ID.

        Identical content -> the existing snapshot is reused untouched.
        Existing ID with divergent content -> SnapshotImmutabilityError.
        """
        if not data:
            raise ValueError("refusing to save an empty snapshot")
        snapshot_id = compute_snapshot_id(data)
        target = self.path_for(snapshot_id)
        if self.exists(snapshot_id):
            existing = self.load_manifest(snapshot_id)
            if existing.row_counts != {s: len(d.bars) for s, d in data.items()}:
                raise SnapshotImmutabilityError(
                    f"snapshot {snapshot_id} exists with different content"
                )
            log.info("snapshot_reused", snapshot_id=snapshot_id)
            return snapshot_id

        metas = [d.meta for d in data.values()]
        providers = {m.provider for m in metas}
        if len(providers) != 1:
            raise ValueError("one snapshot must come from exactly one provider")

        tmp = target.with_suffix(".tmp")
        if tmp.exists():
            raise SnapshotImmutabilityError(f"stale temp dir {tmp}; refusing to proceed")
        tmp.mkdir(parents=True)
        file_hashes: dict[str, str] = {}
        row_counts: dict[str, int] = {}
        schema: dict[str, list[str]] = {}
        ca_summary: dict[str, dict[str, int]] = {}
        per_symbol_meta: dict[str, dict[str, Any]] = {}
        for sym, d in sorted(data.items()):
            for kind, frame in (
                ("bars", d.bars),
                ("dividends", d.dividends.to_frame("amount")),
                ("splits", d.splits.to_frame("ratio")),
            ):
                fname = f"{sym}.{kind}.parquet"
                fpath = tmp / fname
                frame_to_write = frame.copy()
                frame_to_write.index.name = "date"
                frame_to_write.to_parquet(fpath)
                file_hashes[fname] = _file_sha256(fpath)
                _make_readonly(fpath)
            row_counts[sym] = len(d.bars)
            schema[sym] = list(map(str, d.bars.columns))
            ca_summary[sym] = {"dividends": len(d.dividends), "splits": len(d.splits)}
            m = asdict(d.meta)
            m["requested_start"] = str(d.meta.requested_start)
            m["requested_end"] = str(d.meta.requested_end)
            m["actual_start"] = str(d.meta.actual_start) if d.meta.actual_start else None
            m["actual_end"] = str(d.meta.actual_end) if d.meta.actual_end else None
            per_symbol_meta[sym] = m

        m0: ProviderMeta = metas[0]
        starts = [m.actual_start for m in metas if m.actual_start]
        ends = [m.actual_end for m in metas if m.actual_end]
        manifest = SnapshotManifest(
            snapshot_id=snapshot_id,
            provider=m0.provider,
            provider_detail=m0.provider_detail,
            symbols=sorted(data),
            requested_start=str(min(m.requested_start for m in metas)),
            requested_end=str(max(m.requested_end for m in metas)),
            actual_start=str(min(starts)) if starts else None,
            actual_end=str(max(ends)) if ends else None,
            retrieval_ts_utc=max(m.retrieval_ts_utc for m in metas),
            timezone=m0.source_timezone,
            adjustment_mode=m0.adjustment_mode,
            row_counts=row_counts,
            schema=schema,
            file_hashes=file_hashes,
            missing_session_summary=missing_session_summary or {},
            corporate_action_summary=ca_summary,
            validation_status="unvalidated",
            config_hash=config_hash,
            code_version=code_version,
            per_symbol_meta=per_symbol_meta,
        )
        (tmp / _MANIFEST).write_text(json.dumps(asdict(manifest), indent=2, sort_keys=True))
        _make_readonly(tmp / _MANIFEST)
        os.rename(tmp, target)
        log.info("snapshot_written", snapshot_id=snapshot_id, symbols=len(data))
        return snapshot_id

    def load_manifest(self, snapshot_id: str) -> SnapshotManifest:
        raw = json.loads((self.path_for(snapshot_id) / _MANIFEST).read_text())
        return SnapshotManifest(**raw)

    def load(self, snapshot_id: str) -> dict[str, DailyBars]:
        """Load a snapshot, verifying file hashes against the manifest."""
        manifest = self.load_manifest(snapshot_id)
        target = self.path_for(snapshot_id)
        out: dict[str, DailyBars] = {}
        for sym in manifest.symbols:
            frames: dict[str, pd.DataFrame] = {}
            for kind in ("bars", "dividends", "splits"):
                fname = f"{sym}.{kind}.parquet"
                fpath = target / fname
                actual = _file_sha256(fpath)
                if actual != manifest.file_hashes[fname]:
                    raise SnapshotImmutabilityError(
                        f"snapshot {snapshot_id}: {fname} hash mismatch — snapshot corrupted/mutated"
                    )
                frames[kind] = pd.read_parquet(fpath)
            meta_raw = dict(manifest.per_symbol_meta[sym])
            for key in ("requested_start", "requested_end", "actual_start", "actual_end"):
                if meta_raw.get(key):
                    meta_raw[key] = pd.Timestamp(meta_raw[key]).date()
            meta = ProviderMeta(**meta_raw)
            div = (
                frames["dividends"]["amount"]
                if len(frames["dividends"])
                else pd.Series(dtype=float)
            )
            spl = frames["splits"]["ratio"] if len(frames["splits"]) else pd.Series(dtype=float)
            if len(div):
                div.index = pd.DatetimeIndex(div.index)
            if len(spl):
                spl.index = pd.DatetimeIndex(spl.index)
            out[sym] = DailyBars(meta=meta, bars=frames["bars"], dividends=div, splits=spl)
        return out
