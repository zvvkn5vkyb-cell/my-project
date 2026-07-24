from __future__ import annotations

from dataclasses import replace
from datetime import date

import pandas as pd
import pytest

from quantfolio.calendars import expected_sessions
from quantfolio.config import ValidationConfig
from quantfolio.validation.checks import (
    Severity,
    check_adjustment_consistency,
    check_dividends,
    check_extreme_returns,
    check_index_integrity,
    check_missing_sessions,
    check_price_sanity,
    check_splits,
    check_stale_prices,
    check_zero_volume,
    validate_daily_bars,
)
from tests.conftest import synthetic_daily_bars

CFG = ValidationConfig()


def _codes(issues: list) -> set[str]:  # type: ignore[type-arg]
    return {i.code for i in issues}


def _sessions_for(d) -> pd.DatetimeIndex:  # type: ignore[no-untyped-def]
    return expected_sessions("XNYS", d.bars.index.min().date(), d.bars.index.max().date())


class TestCleanFixturePasses:
    def test_no_events(self) -> None:
        d = synthetic_daily_bars()
        result = validate_daily_bars(d, _sessions_for(d), CFG)
        assert result.status == "pass", [i.message for i in result.issues]

    def test_with_dividend_and_split(self) -> None:
        d = synthetic_daily_bars(
            dividends={date(2020, 3, 20): 1.4},
            splits={date(2020, 5, 15): 2.0},
        )
        result = validate_daily_bars(d, _sessions_for(d), CFG)
        assert result.status == "pass", [i.message for i in result.issues]


class TestIndexIntegrity:
    def test_duplicate_dates_error(self) -> None:
        d = synthetic_daily_bars()
        dup = pd.concat([d.bars, d.bars.iloc[[10]]]).sort_index()
        issues = check_index_integrity(replace(d, bars=dup))
        assert "duplicate_dates" in _codes(issues)
        assert any(i.severity == Severity.ERROR for i in issues)

    def test_non_monotonic_error(self) -> None:
        d = synthetic_daily_bars()
        shuffled = pd.concat([d.bars.iloc[50:], d.bars.iloc[:50]])
        issues = check_index_integrity(replace(d, bars=shuffled))
        assert "non_monotonic_dates" in _codes(issues)


class TestPriceSanity:
    def test_high_below_low_error(self) -> None:
        d = synthetic_daily_bars()
        bad = d.bars.copy()
        bad.iloc[5, bad.columns.get_loc("high")] = bad.iloc[5]["low"] * 0.5
        issues = check_price_sanity(replace(d, bars=bad))
        assert "bad_ohlc_relation" in _codes(issues)

    def test_nonpositive_price_error(self) -> None:
        d = synthetic_daily_bars()
        bad = d.bars.copy()
        bad.iloc[3, bad.columns.get_loc("close")] = -1.0
        issues = check_price_sanity(replace(d, bars=bad))
        assert "nonpositive_prices" in _codes(issues)

    def test_negative_volume_error(self) -> None:
        d = synthetic_daily_bars()
        bad = d.bars.copy()
        bad.iloc[3, bad.columns.get_loc("volume")] = -10.0
        issues = check_price_sanity(replace(d, bars=bad))
        assert "negative_volume" in _codes(issues)


class TestSessions:
    def test_missing_session_detected(self) -> None:
        d = synthetic_daily_bars()
        gapped = d.bars.drop(d.bars.index[20])
        issues = check_missing_sessions(replace(d, bars=gapped), _sessions_for(d), CFG)
        assert "missing_sessions" in _codes(issues)
        missing = next(i for i in issues if i.code == "missing_sessions")
        assert missing.severity == Severity.ERROR
        assert missing.details["count"] == 1

    def test_off_calendar_date_flagged(self) -> None:
        d = synthetic_daily_bars()
        extra = d.bars.copy()
        # 2020-07-04 week Saturday
        extra.loc[pd.Timestamp("2020-06-06")] = extra.iloc[0]
        extra = extra.sort_index()
        issues = check_missing_sessions(replace(d, bars=extra), _sessions_for(d), CFG)
        assert "unexpected_sessions" in _codes(issues)


class TestStaleAndVolume:
    def test_stale_run_detected(self) -> None:
        d = synthetic_daily_bars()
        flat = d.bars.copy()
        flat.iloc[30:40, flat.columns.get_loc("close")] = 100.0
        issues = check_stale_prices(replace(d, bars=flat), CFG)
        assert "stale_prices" in _codes(issues)
        assert issues[0].details["run_length"] == 10

    def test_short_run_ignored(self) -> None:
        d = synthetic_daily_bars()
        flat = d.bars.copy()
        flat.iloc[30:33, flat.columns.get_loc("close")] = 100.0
        assert check_stale_prices(replace(d, bars=flat), CFG) == []

    def test_zero_volume_warn(self) -> None:
        d = synthetic_daily_bars()
        z = d.bars.copy()
        z.iloc[7, z.columns.get_loc("volume")] = 0.0
        issues = check_zero_volume(replace(d, bars=z))
        assert issues
        assert issues[0].severity == Severity.WARN


class TestExtremeReturns:
    def test_unexplained_jump_warn_then_error(self) -> None:
        d = synthetic_daily_bars()
        b = d.bars.copy()
        col = b.columns.get_loc("close")
        b.iloc[40, col] = b.iloc[39, col] * 1.30  # > warn, < error
        issues = check_extreme_returns(replace(d, bars=b), CFG)
        assert any(i.code == "extreme_return" and i.severity == Severity.WARN for i in issues)
        b.iloc[40, col] = b.iloc[39, col] * 2.0  # > error threshold
        issues = check_extreme_returns(replace(d, bars=b), CFG)
        assert any(i.code == "extreme_return" and i.severity == Severity.ERROR for i in issues)

    def test_split_day_move_is_info_not_error(self) -> None:
        d = synthetic_daily_bars(splits={date(2020, 5, 15): 2.0})
        issues = check_extreme_returns(d, CFG)
        split_issues = [i for i in issues if "split" in i.code]
        assert split_issues
        assert all(i.severity == Severity.INFO for i in split_issues)


class TestSplits:
    def test_consistent_split_passes(self) -> None:
        d = synthetic_daily_bars(splits={date(2020, 5, 15): 2.0})
        assert check_splits(d) == []

    def test_wrong_declared_ratio_error(self) -> None:
        d = synthetic_daily_bars(splits={date(2020, 5, 15): 2.0})
        lied = d.splits.copy()
        lied.iloc[0] = 3.0
        issues = check_splits(replace(d, splits=lied))
        assert "split_price_inconsistent" in _codes(issues)


class TestDividends:
    def test_clean_dividend_passes(self) -> None:
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        assert check_dividends(d, CFG) == []

    def test_nonpositive_dividend_error(self) -> None:
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        neg = d.dividends.copy()
        neg.iloc[0] = -0.5
        issues = check_dividends(replace(d, dividends=neg), CFG)
        assert "nonpositive_dividend" in _codes(issues)

    def test_implausible_dividend_error(self) -> None:
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        huge = d.dividends.copy()
        huge.iloc[0] = 50.0  # 50% of a ~100 price
        issues = check_dividends(replace(d, dividends=huge), CFG)
        assert "implausible_dividend" in _codes(issues)

    def test_duplicate_exdates_error(self) -> None:
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        dup = pd.concat([d.dividends, d.dividends])
        issues = check_dividends(replace(d, dividends=dup), CFG)
        assert "duplicate_dividends" in _codes(issues)


class TestAdjustmentIdentity:
    """The core anti-double-counting defense."""

    def test_correct_adjustment_passes(self) -> None:
        d = synthetic_daily_bars(
            dividends={date(2020, 3, 20): 1.4}, splits={date(2020, 5, 15): 2.0}
        )
        assert check_adjustment_consistency(d, CFG) == []

    def test_double_counted_dividend_detected(self) -> None:
        """Adjusted series built as if the dividend were paid twice."""
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        b = d.bars.copy()
        close = b["close"]
        div2 = d.dividends.reindex(b.index).fillna(0.0) * 2.0  # double count
        tr = (close + div2) / close.shift(1)
        tr.iloc[0] = 1.0
        idx = tr.cumprod()
        b["adj_close"] = idx / idx.iloc[-1] * close.iloc[-1]
        issues = check_adjustment_consistency(replace(d, bars=b), CFG)
        assert "adjusted_raw_identity_violation" in _codes(issues)

    def test_missing_dividend_in_adjustment_detected(self) -> None:
        """Vendor adjusted series that ignores a real dividend."""
        d = synthetic_daily_bars(dividends={date(2020, 3, 20): 1.4})
        b = d.bars.copy()
        close = b["close"]
        tr = close / close.shift(1)  # price-only, dividend dropped
        tr.iloc[0] = 1.0
        idx = tr.cumprod()
        b["adj_close"] = idx / idx.iloc[-1] * close.iloc[-1]
        issues = check_adjustment_consistency(replace(d, bars=b), CFG)
        assert "adjusted_raw_identity_violation" in _codes(issues)


class TestInception:
    def test_mismatch_warns(self) -> None:
        # Data observed well BEFORE the declared inception = suspicious backfill.
        d = synthetic_daily_bars(start=date(2020, 1, 2))
        result = validate_daily_bars(
            d, _sessions_for(d), CFG, declared_inception=pd.Timestamp("2020-03-01")
        )
        assert any(i.code == "inception_mismatch" for i in result.issues)

    def test_close_match_silent(self) -> None:
        d = synthetic_daily_bars(start=date(2020, 1, 2))
        result = validate_daily_bars(
            d, _sessions_for(d), CFG, declared_inception=pd.Timestamp("2020-01-02")
        )
        assert not any(i.code == "inception_mismatch" for i in result.issues)


@pytest.mark.parametrize("bad_code", ["duplicate_dates"])
def test_full_battery_fails_on_error(bad_code: str) -> None:
    d = synthetic_daily_bars()
    dup = pd.concat([d.bars, d.bars.iloc[[10]]]).sort_index()
    result = validate_daily_bars(replace(d, bars=dup), _sessions_for(d), CFG)
    assert result.status == "fail"
    assert bad_code in _codes(result.issues)
