"""Live-provider integration tests.

Marked ``integration`` and EXCLUDED from deterministic CI: they depend on
external vendor availability and rate limits. Run explicitly with
``uv run pytest -m integration``.
"""

from __future__ import annotations

from datetime import date

import pytest

from quantfolio.config import ProvidersConfig
from quantfolio.providers.stooq import StooqProvider
from quantfolio.providers.yahoo import YahooProvider

pytestmark = pytest.mark.integration

CFG = ProvidersConfig(max_retries=2, backoff_base_s=3.0)
START, END = date(2021, 1, 4), date(2021, 3, 31)


def test_stooq_live_spy() -> None:
    d = StooqProvider(CFG).fetch_daily("SPY", START, END)
    assert len(d.bars) > 50
    assert d.meta.adjustment_mode == "fully_adjusted_only"


def test_yahoo_live_spy() -> None:
    d = YahooProvider(CFG).fetch_daily("SPY", START, END)
    assert len(d.bars) > 50
    assert "adj_close" in d.bars.columns
    assert len(d.dividends) >= 1  # SPY paid a Q1-2021 dividend
