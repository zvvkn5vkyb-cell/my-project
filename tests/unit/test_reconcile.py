from __future__ import annotations

from dataclasses import replace
from datetime import date

import pandas as pd

from quantfolio.config import ValidationConfig
from quantfolio.validation.checks import total_return_series
from quantfolio.validation.reconcile import reconcile_symbol, reconcile_universe, write_reports
from tests.conftest import as_fully_adjusted, synthetic_daily_bars

CFG = ValidationConfig()


class TestTotalReturnConstruction:
    def test_raw_plus_events_equals_designed_return(self) -> None:
        d = synthetic_daily_bars(
            daily_ret=0.0015,
            dividends={date(2020, 3, 20): 1.4},
            splits={date(2020, 5, 15): 2.0},
        )
        tr = total_return_series(d)
        # Every day's total return is exactly the designed constant.
        assert (tr - 0.0015).abs().max() < 1e-12

    def test_adjusted_only_matches_raw_construction(self) -> None:
        raw = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        adj = as_fully_adjusted(raw)
        tr_raw = total_return_series(raw)
        tr_adj = total_return_series(adj)
        common = tr_raw.index.intersection(tr_adj.index)
        assert (tr_raw.loc[common] - tr_adj.loc[common]).abs().max() < 1e-10


class TestReconcileSymbol:
    def test_agreeing_providers_pass(self) -> None:
        raw = synthetic_daily_bars(
            dividends={date(2020, 3, 20): 1.4}, splits={date(2020, 5, 15): 2.0}
        )
        rec = reconcile_symbol(raw, as_fully_adjusted(raw), CFG)
        assert rec.status == "pass"
        assert rec.n_breaches == 0
        assert rec.n_common > 100

    def test_single_bad_day_fails_hard_cap(self) -> None:
        raw = synthetic_daily_bars()
        other = as_fully_adjusted(raw)
        bad = other.bars.copy()
        col = bad.columns.get_loc("close")
        bad.iloc[60, col] = bad.iloc[60, col] * 1.10  # 10% one-day divergence
        rec = reconcile_symbol(raw, replace(other, bars=bad), CFG)
        assert rec.status == "fail"
        assert any("hard cap" in r for r in rec.reasons)

    def test_many_small_diffs_fail_breach_fraction(self) -> None:
        raw = synthetic_daily_bars()
        other = as_fully_adjusted(raw)
        bad = other.bars.copy()
        col = bad.columns.get_loc("close")
        # Alternate small perturbations on many days: each ~40bp daily return
        # error (>25bp tolerance, <2% hard cap) on >0.5% of days.
        for i in range(10, 60, 4):
            bad.iloc[i, col] = bad.iloc[i, col] * 1.004
        rec = reconcile_symbol(raw, replace(other, bars=bad), CFG)
        assert rec.status == "fail"
        assert any("exceed daily tolerance" in r for r in rec.reasons)

    def test_disjoint_dates_no_overlap(self) -> None:
        a = synthetic_daily_bars(start=date(2019, 1, 2), end=date(2019, 6, 28))
        b = synthetic_daily_bars(start=date(2020, 1, 2), end=date(2020, 6, 30))
        rec = reconcile_symbol(a, as_fully_adjusted(b), CFG)
        assert rec.status == "no_overlap"


class TestReconcileUniverse:
    def test_symbol_on_one_side_only_fails(self) -> None:
        spy = synthetic_daily_bars("SPY")
        bil = synthetic_daily_bars("BIL", base_price=91.0, daily_ret=0.0001)
        report = reconcile_universe(
            {"SPY": spy, "BIL": bil},
            {"SPY": as_fully_adjusted(spy)},
            CFG,
        )
        assert report.status == "fail"
        assert any("only one provider" in r for s in report.symbols for r in s.reasons)

    def test_reports_written(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        spy = synthetic_daily_bars("SPY")
        report = reconcile_universe({"SPY": spy}, {"SPY": as_fully_adjusted(spy)}, CFG)
        jpath, tpath = write_reports(report, tmp_path, "recon-test")
        assert jpath.is_file()
        assert tpath.is_file()
        assert '"status": "pass"' in jpath.read_text()
        assert "PASS" in tpath.read_text()


def test_never_mixes_adjusted_returns_with_dividends() -> None:
    """A fully-adjusted source must be read as price-only returns even if a
    dividends series is (wrongly) attached to it."""
    raw = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
    adj = as_fully_adjusted(raw)
    contaminated = replace(adj, dividends=raw.dividends)
    tr = total_return_series(contaminated)
    s = pd.Series(tr)
    # If dividends were double-counted the ex-date return would jump by ~1.4%.
    assert (s - 0.001).abs().max() < 1e-10
