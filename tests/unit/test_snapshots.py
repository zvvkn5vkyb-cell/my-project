from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from quantfolio.snapshots import SnapshotImmutabilityError, SnapshotStore
from quantfolio.snapshots.store import compute_snapshot_id
from tests.conftest import synthetic_daily_bars


def _data(daily_ret: float = 0.001) -> dict[str, object]:
    return {
        "SPY": synthetic_daily_bars("SPY", daily_ret=daily_ret),
        "BIL": synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001),
    }


class TestDeterministicHashing:
    def test_same_content_same_id(self) -> None:
        assert compute_snapshot_id(_data()) == compute_snapshot_id(_data())  # type: ignore[arg-type]

    def test_different_content_different_id(self) -> None:
        assert compute_snapshot_id(_data()) != compute_snapshot_id(_data(0.002))  # type: ignore[arg-type]

    def test_save_is_reproducible(self, tmp_path: Path) -> None:
        s1 = SnapshotStore(tmp_path / "a").save(_data())  # type: ignore[arg-type]
        s2 = SnapshotStore(tmp_path / "b").save(_data())  # type: ignore[arg-type]
        assert s1 == s2


class TestImmutability:
    def test_identical_resave_reuses(self, tmp_path: Path) -> None:
        store = SnapshotStore(tmp_path)
        sid1 = store.save(_data())  # type: ignore[arg-type]
        sid2 = store.save(_data())  # type: ignore[arg-type]
        assert sid1 == sid2
        assert store.list_snapshots() == [sid1]

    def test_files_are_readonly(self, tmp_path: Path) -> None:
        # Mode bits carry no write permission (root bypasses modes, so the
        # binding integrity guarantee is hash verification on load — below).
        store = SnapshotStore(tmp_path)
        sid = store.save(_data())  # type: ignore[arg-type]
        for f in store.path_for(sid).iterdir():
            assert f.stat().st_mode & 0o222 == 0, f"{f.name} is writable"

    def test_load_detects_tampering(self, tmp_path: Path) -> None:
        store = SnapshotStore(tmp_path)
        sid = store.save(_data())  # type: ignore[arg-type]
        victim = store.path_for(sid) / "SPY.bars.parquet"
        victim.chmod(0o644)
        with victim.open("ab") as fh:
            fh.write(b"\x00")
        with pytest.raises(SnapshotImmutabilityError, match="hash mismatch"):
            store.load(sid)

    def test_empty_snapshot_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="empty"):
            SnapshotStore(tmp_path).save({})


class TestRoundTrip:
    def test_load_returns_equal_frames(self, tmp_path: Path) -> None:
        store = SnapshotStore(tmp_path)
        original = _data()
        sid = store.save(original, config_hash="abc123", code_version="0.1.0")  # type: ignore[arg-type]
        loaded = store.load(sid)
        assert set(loaded) == {"SPY", "BIL"}
        spy_in = original["SPY"].bars  # type: ignore[union-attr]
        spy_out = loaded["SPY"].bars
        assert spy_in["close"].equals(spy_out["close"])
        assert loaded["SPY"].meta.provider == "synthetic_raw"
        assert loaded["SPY"].meta.requested_start == date(2020, 1, 2)

    def test_manifest_fields(self, tmp_path: Path) -> None:
        store = SnapshotStore(tmp_path)
        sid = store.save(
            _data(),  # type: ignore[arg-type]
            missing_session_summary={"SPY": 0, "BIL": 0},
            config_hash="deadbeef",
            code_version="0.1.0",
        )
        m = store.load_manifest(sid)
        assert m.snapshot_id == sid
        assert m.symbols == ["BIL", "SPY"]
        assert m.provider == "synthetic_raw"
        assert m.config_hash == "deadbeef"
        assert m.validation_status == "unvalidated"
        assert set(m.file_hashes) == {
            f"{s}.{k}.parquet" for s in ("SPY", "BIL") for k in ("bars", "dividends", "splits")
        }
        assert m.row_counts["SPY"] > 100
        assert m.timezone == "America/New_York"
        assert m.adjustment_mode == "raw_plus_adjusted"
