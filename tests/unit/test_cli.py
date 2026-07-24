from __future__ import annotations

from dataclasses import replace
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import yaml
from typer.testing import CliRunner

import quantfolio.cli as cli_mod
from quantfolio.config import load_config
from quantfolio.providers.base import DailyBars, DataProvider
from quantfolio.snapshots import SnapshotStore
from tests.conftest import as_fully_adjusted, synthetic_daily_bars

runner = CliRunner()


def _write_config(tmp_path: Path) -> Path:
    cfg = {
        "universe": [
            {"ticker": "SPY", "role": "risk"},
            {"ticker": "BIL", "role": "defensive"},
        ],
        "cache_dir": str(tmp_path / "snapshots"),
        "reports_dir": str(tmp_path / "reports"),
        "logging": {"level": "WARNING", "fmt": "console"},
    }
    p = tmp_path / "data.yaml"
    p.write_text(yaml.safe_dump(cfg))
    return p


class RecordingProvider(DataProvider):
    """Synthetic provider that records the date range it was asked for."""

    name = "recording"

    def __init__(self) -> None:
        self.requests: list[tuple[str, date, date]] = []

    def fetch_daily(self, symbol: str, start: date, end: date) -> DailyBars:
        self.requests.append((symbol, start, end))
        return synthetic_daily_bars(symbol, start=date(2020, 1, 2), end=date(2020, 6, 30))


@pytest.fixture
def fake_provider(monkeypatch: pytest.MonkeyPatch) -> RecordingProvider:
    prov = RecordingProvider()
    monkeypatch.setattr(cli_mod, "make_provider", lambda name, cfg: prov)
    return prov


class TestFetchCommand:
    def test_fetch_writes_snapshot(self, tmp_path: Path, fake_provider: RecordingProvider) -> None:
        cfg_path = _write_config(tmp_path)
        result = runner.invoke(cli_mod.app, ["fetch", "-c", str(cfg_path)])
        assert result.exit_code == 0, result.output
        snap_id = result.output.strip().splitlines()[-1]
        store = SnapshotStore(tmp_path / "snapshots")
        assert store.exists(snap_id)

    def test_fetch_end_is_clamped_by_oos_gate(
        self, tmp_path: Path, fake_provider: RecordingProvider, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("QUANTFOLIO_ALLOW_OOS", raising=False)
        cfg_path = _write_config(tmp_path)
        result = runner.invoke(
            cli_mod.app,
            ["fetch", "-c", str(cfg_path), "--end", "2100-01-01"],
        )
        assert result.exit_code == 0, result.output
        cfg = load_config(cfg_path)
        for _sym, _start, end in fake_provider.requests:
            assert end < cfg.samples.oos_start  # provider never even ASKED for OOS data


def _save_snapshot(tmp_path: Path, data: dict[str, DailyBars]) -> str:
    return SnapshotStore(tmp_path / "snapshots").save(data)


class TestValidateCommand:
    def test_clean_snapshot_exits_zero(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        sid = _save_snapshot(
            tmp_path,
            {
                "SPY": synthetic_daily_bars("SPY"),
                "BIL": synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001),
            },
        )
        result = runner.invoke(cli_mod.app, ["validate", sid, "-c", str(cfg_path)])
        assert result.exit_code == 0, result.output
        assert (tmp_path / "reports").glob("validate.*.json")

    def test_corrupt_snapshot_exits_nonzero(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        spy = synthetic_daily_bars("SPY")
        bad = spy.bars.copy()
        bad.iloc[5, bad.columns.get_loc("high")] = bad.iloc[5]["low"] * 0.5
        sid = _save_snapshot(
            tmp_path,
            {
                "SPY": replace(spy, bars=bad),
                "BIL": synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001),
            },
        )
        result = runner.invoke(cli_mod.app, ["validate", sid, "-c", str(cfg_path)])
        assert result.exit_code == 1


class TestReconcileCommand:
    def test_agreeing_snapshots_pass(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        spy = synthetic_daily_bars("SPY")
        bil = synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001)
        sid_a = _save_snapshot(tmp_path, {"SPY": spy, "BIL": bil})
        sid_b = _save_snapshot(
            tmp_path, {"SPY": as_fully_adjusted(spy), "BIL": as_fully_adjusted(bil)}
        )
        result = runner.invoke(cli_mod.app, ["reconcile", sid_a, sid_b, "-c", str(cfg_path)])
        assert result.exit_code == 0, result.output
        assert "PASS" in result.output

    def test_divergent_snapshots_fail(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        spy = synthetic_daily_bars("SPY")
        bil = synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001)
        other = as_fully_adjusted(spy)
        bad = other.bars.copy()
        bad.iloc[60, bad.columns.get_loc("close")] *= 1.10
        sid_a = _save_snapshot(tmp_path, {"SPY": spy, "BIL": bil})
        sid_b = _save_snapshot(
            tmp_path,
            {"SPY": replace(other, bars=bad), "BIL": as_fully_adjusted(bil)},
        )
        result = runner.invoke(cli_mod.app, ["reconcile", sid_a, sid_b, "-c", str(cfg_path)])
        assert result.exit_code == 1


class TestInspectAndAvailability:
    def test_inspect_prints_manifest(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        sid = _save_snapshot(
            tmp_path,
            {
                "SPY": synthetic_daily_bars("SPY"),
                "BIL": synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001),
            },
        )
        result = runner.invoke(cli_mod.app, ["inspect-snapshot", sid, "-c", str(cfg_path)])
        assert result.exit_code == 0
        assert sid in result.output
        assert "row_counts" in result.output

    def test_availability_writes_table(self, tmp_path: Path) -> None:
        cfg_path = _write_config(tmp_path)
        sid = _save_snapshot(
            tmp_path,
            {
                "SPY": synthetic_daily_bars("SPY"),
                "BIL": synthetic_daily_bars(
                    "BIL",
                    base_price=91.0,
                    daily_ret=0.0001,
                    dividends={date(2020, 3, 20): 0.02},
                ),
            },
        )
        result = runner.invoke(cli_mod.app, ["availability", sid, "-c", str(cfg_path)])
        assert result.exit_code == 0, result.output
        csvs = list((tmp_path / "reports").glob("availability.*.csv"))
        assert len(csvs) == 1
        table = pd.read_csv(csvs[0], index_col=0)
        assert table.loc["BIL", "first_dividend"] == "2020-03-20"


def test_missing_snapshot_fails_nonzero(tmp_path: Path) -> None:
    cfg_path = _write_config(tmp_path)
    result = runner.invoke(cli_mod.app, ["validate", "doesnotexist", "-c", str(cfg_path)])
    assert result.exit_code != 0
