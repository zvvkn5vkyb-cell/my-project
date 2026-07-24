"""quantfolio command-line interface.

Commands exit nonzero whenever material validation requirements fail, so
they compose safely in scripts and CI (fail closed).
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path
from typing import Annotated

import pandas as pd
import structlog
import typer

from quantfolio import __version__
from quantfolio.calendars import expected_sessions
from quantfolio.config import AppConfig, config_hash, load_config
from quantfolio.eligibility import availability_table
from quantfolio.gate import clamp_fetch_end
from quantfolio.logging_setup import setup_logging
from quantfolio.providers import DailyBars, make_provider
from quantfolio.snapshots import SnapshotStore
from quantfolio.validation.checks import Severity, validate_daily_bars
from quantfolio.validation.reconcile import reconcile_universe, write_reports

app = typer.Typer(name="quantfolio", add_completion=False, no_args_is_help=True)
log = structlog.get_logger(__name__)

ConfigOpt = Annotated[Path, typer.Option("--config", "-c", help="Path to YAML config")]


def _load(config_path: Path) -> AppConfig:
    cfg = load_config(config_path)
    setup_logging(cfg.logging)
    return cfg


def _missing_sessions_summary(cfg: AppConfig, data: dict[str, DailyBars]) -> dict[str, int]:
    out: dict[str, int] = {}
    for sym, d in data.items():
        bars = d.bars
        if len(bars) == 0:
            out[sym] = 0
            continue
        sess = expected_sessions(
            cfg.calendar.exchange, bars.index.min().date(), bars.index.max().date()
        )
        out[sym] = len(sess.difference(pd.DatetimeIndex(bars.index)))
    return out


@app.command()
def fetch(
    config: ConfigOpt = Path("config/data.yaml"),
    provider: Annotated[str, typer.Option(help="Provider name: yahoo | stooq")] = "",
    start: Annotated[str, typer.Option(help="YYYY-MM-DD")] = "1990-01-01",
    end: Annotated[str, typer.Option(help="YYYY-MM-DD; clamped by the OOS gate")] = "2100-01-01",
) -> None:
    """Fetch the configured universe into an immutable snapshot."""
    cfg = _load(config)
    name = provider or cfg.providers.canonical
    prov = make_provider(name, cfg.providers)
    start_d = date.fromisoformat(start)
    end_d = clamp_fetch_end(cfg, date.fromisoformat(end))
    log.info("fetch_start", provider=name, start=str(start_d), end=str(end_d), symbols=cfg.tickers)
    data = prov.fetch_universe(cfg.tickers, start_d, end_d)
    store = SnapshotStore(cfg.cache_dir)
    snap_id = store.save(
        data,
        missing_session_summary=_missing_sessions_summary(cfg, dict(data)),
        config_hash=config_hash(cfg),
        code_version=__version__,
    )
    typer.echo(snap_id)


@app.command()
def validate(
    snapshot: Annotated[str, typer.Argument(help="Snapshot ID")],
    config: ConfigOpt = Path("config/data.yaml"),
) -> None:
    """Run the data-quality check battery on a snapshot; nonzero exit on ERROR."""
    cfg = _load(config)
    store = SnapshotStore(cfg.cache_dir)
    data = store.load(snapshot)
    any_fail = False
    report: dict[str, object] = {"snapshot_id": snapshot, "symbols": {}}
    for sym in sorted(data):
        d = data[sym]
        sess = expected_sessions(
            cfg.calendar.exchange, d.bars.index.min().date(), d.bars.index.max().date()
        )
        spec = cfg.symbol(sym)
        declared = pd.Timestamp(spec.declared_inception) if spec.declared_inception else None
        result = validate_daily_bars(d, sess, cfg.validation, declared)
        report["symbols"][sym] = {  # type: ignore[index]
            "status": result.status,
            "issues": [asdict(i) for i in result.issues],
        }
        for issue in result.issues:
            emit = (
                log.error
                if issue.severity == Severity.ERROR
                else (log.warning if issue.severity == Severity.WARN else log.info)
            )
            emit("validation_issue", symbol=sym, code=issue.code, msg=issue.message)
        if result.status == "fail":
            any_fail = True
        typer.echo(f"{sym:8} {result.status}")
    out = cfg.reports_dir / f"validate.{snapshot[:12]}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True, default=str))
    typer.echo(f"report: {out}")
    if any_fail:
        raise typer.Exit(code=1)


@app.command()
def reconcile(
    snapshot_a: Annotated[str, typer.Argument(help="Snapshot ID (candidate canonical)")],
    snapshot_b: Annotated[str, typer.Argument(help="Snapshot ID (cross-check)")],
    config: ConfigOpt = Path("config/data.yaml"),
) -> None:
    """Cross-provider total-return reconciliation; nonzero exit on failure."""
    cfg = _load(config)
    store = SnapshotStore(cfg.cache_dir)
    data_a = store.load(snapshot_a)
    data_b = store.load(snapshot_b)
    report = reconcile_universe(data_a, data_b, cfg.validation)
    stem = f"reconcile.{snapshot_a[:8]}.{snapshot_b[:8]}"
    jpath, tpath = write_reports(report, cfg.reports_dir, stem)
    typer.echo(tpath.read_text())
    typer.echo(f"reports: {jpath} {tpath}")
    if report.status != "pass":
        raise typer.Exit(code=1)


@app.command("inspect-snapshot")
def inspect_snapshot(
    snapshot: Annotated[str, typer.Argument(help="Snapshot ID")],
    config: ConfigOpt = Path("config/data.yaml"),
) -> None:
    """Print a snapshot's manifest summary."""
    cfg = _load(config)
    store = SnapshotStore(cfg.cache_dir)
    m = store.load_manifest(snapshot)
    typer.echo(json.dumps(asdict(m), indent=2, sort_keys=True))


@app.command()
def availability(
    snapshot: Annotated[str, typer.Argument(help="Snapshot ID")],
    config: ConfigOpt = Path("config/data.yaml"),
) -> None:
    """Write the verified data-availability table for a snapshot."""
    cfg = _load(config)
    store = SnapshotStore(cfg.cache_dir)
    data = store.load(snapshot)
    missing = _missing_sessions_summary(cfg, dict(data))
    table = availability_table(data, cfg, missing)
    out = cfg.reports_dir / f"availability.{snapshot[:12]}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out)
    typer.echo(table.to_string())
    typer.echo(f"report: {out}")


if __name__ == "__main__":
    app()
