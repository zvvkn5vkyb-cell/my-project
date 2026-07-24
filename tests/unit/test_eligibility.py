from __future__ import annotations

from datetime import date

import pandas as pd

from quantfolio.config import AppConfig, SymbolSpec
from quantfolio.eligibility import availability_table, eligible_at
from tests.conftest import synthetic_daily_bars


def _cfg() -> AppConfig:
    return AppConfig(
        universe=(
            SymbolSpec(ticker="SPY", role="risk", declared_inception=date(1993, 1, 22)),
            SymbolSpec(ticker="BIL", role="defensive", declared_inception=date(2007, 5, 25)),
        )
    )


def _table() -> pd.DataFrame:
    data = {
        "SPY": synthetic_daily_bars("SPY", start=date(2019, 1, 2), end=date(2020, 6, 30)),
        "BIL": synthetic_daily_bars(
            "BIL",
            start=date(2020, 1, 2),
            end=date(2020, 6, 30),
            dividends={date(2020, 3, 20): 0.02},
        ),
    }
    return availability_table(data, _cfg(), {"SPY": 0, "BIL": 0})


class TestAvailabilityTable:
    def test_fields_populated(self) -> None:
        t = _table()
        assert t.loc["SPY", "first_raw_price"] == "2019-01-02"
        assert t.loc["BIL", "first_raw_price"] == "2020-01-02"
        assert t.loc["BIL", "first_dividend"] == "2020-03-20"
        assert pd.isna(t.loc["SPY", "first_dividend"])  # DataFrame stores None as NaN
        assert t.loc["SPY", "first_adjusted_price"] == "2019-01-02"
        assert t.loc["SPY", "first_nonzero_volume"] == "2019-01-02"
        assert t.loc["SPY", "declared_inception"] == "1993-01-22"
        assert int(t.loc["SPY", "n_rows"]) > 300

    def test_eligible_from_is_first_observed_date(self) -> None:
        t = _table()
        assert t.loc["BIL", "eligible_from"] == "2020-01-02"


class TestPreInceptionProhibition:
    def test_not_eligible_before_data_exists(self) -> None:
        t = _table()
        assert not eligible_at(t, "BIL", pd.Timestamp("2019-12-31"))
        assert eligible_at(t, "BIL", pd.Timestamp("2020-01-02"))

    def test_unknown_symbol_never_eligible(self) -> None:
        t = _table()
        assert not eligible_at(t, "GLD", pd.Timestamp("2020-06-01"))

    def test_dynamic_universe_at_date(self) -> None:
        t = _table()
        on = pd.Timestamp("2019-06-03")
        available = [s for s in t.index if eligible_at(t, s, on)]
        assert available == ["SPY"]  # BIL genuinely unavailable that day
