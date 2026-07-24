"""Shared synthetic fixtures.

All fixtures are deterministic and offline: prices follow known analytic
paths so every expected answer can be computed independently of the code
under test.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from quantfolio.calendars import expected_sessions
from quantfolio.config import (
    AppConfig,
    OOSAccessConfig,
    SampleConfig,
    SymbolSpec,
)
from quantfolio.providers.base import DailyBars, ProviderMeta


def make_meta(
    symbol: str = "SPY",
    provider: str = "synthetic_raw",
    adjustment_mode: str = "raw_plus_adjusted",
    start: date = date(2020, 1, 2),
    end: date = date(2021, 12, 31),
) -> ProviderMeta:
    return ProviderMeta(
        provider=provider,
        provider_detail="synthetic test data",
        symbol=symbol,
        symbol_vendor=symbol.lower(),
        requested_start=start,
        requested_end=end,
        actual_start=start,
        actual_end=end,
        retrieval_ts_utc="2026-07-24T00:00:00+00:00",
        source_timezone="America/New_York",
        adjustment_mode=adjustment_mode,  # type: ignore[arg-type]
        request_info={},
    )


def synthetic_daily_bars(
    symbol: str = "SPY",
    start: date = date(2020, 1, 2),
    end: date = date(2020, 6, 30),
    base_price: float = 100.0,
    daily_ret: float = 0.001,
    dividends: dict[date, float] | None = None,
    splits: dict[date, float] | None = None,
    volume: float = 1_000_000.0,
    provider: str = "synthetic_raw",
) -> DailyBars:
    """Deterministic raw-price series with exact, analytically known events.

    Total return each day is exactly ``daily_ret``: dividends reduce the
    price path so that price return + dividend = daily_ret; splits divide
    the price without changing economic value. ``adj_close`` is constructed
    from the exact total-return identity, anchored at the final close.
    """
    dividends = dividends or {}
    splits = splits or {}
    sessions = expected_sessions("XNYS", start, end)
    div_s = pd.Series({pd.Timestamp(d): amt for d, amt in dividends.items()}, dtype=float)
    spl_s = pd.Series({pd.Timestamp(d): r for d, r in splits.items()}, dtype=float)

    closes: list[float] = []
    prev = base_price
    for ts in sessions:
        d_amt = float(div_s.get(ts, 0.0))
        ratio = float(spl_s.get(ts, 1.0))
        # Solve (close_t * ratio + div_t) / prev - 1 == daily_ret exactly.
        close_t = (prev * (1.0 + daily_ret) - d_amt) / ratio
        closes.append(close_t)
        prev = close_t
    close = pd.Series(closes, index=sessions, dtype=float)

    bars = pd.DataFrame(
        {
            "open": close * 0.999,
            "high": close * 1.002,
            "low": close * 0.997,
            "close": close,
            "volume": volume,
        }
    )
    # Exact adjusted close: cumulative total-return index anchored at last close.
    div_al = div_s.reindex(sessions).fillna(0.0)
    spl_al = spl_s.reindex(sessions).fillna(1.0)
    tr = (close * spl_al + div_al) / close.shift(1)
    tr.iloc[0] = 1.0
    idx = tr.cumprod()
    adj = idx / idx.iloc[-1] * close.iloc[-1]
    bars["adj_close"] = adj

    if len(div_s):
        div_s.index = pd.DatetimeIndex(div_s.index)
    if len(spl_s):
        spl_s.index = pd.DatetimeIndex(spl_s.index)
    return DailyBars(
        meta=make_meta(symbol=symbol, provider=provider, start=start, end=end),
        bars=bars,
        dividends=div_s.sort_index(),
        splits=spl_s.sort_index(),
    )


def as_fully_adjusted(d: DailyBars, provider: str = "synthetic_adj") -> DailyBars:
    """Re-express a raw fixture the way a Stooq-style vendor would serve it."""
    b = d.bars
    factor = b["adj_close"] / b["close"]
    bars = pd.DataFrame(
        {
            "open": b["open"] * factor,
            "high": b["high"] * factor,
            "low": b["low"] * factor,
            "close": b["adj_close"],
            "volume": b["volume"],
        }
    )
    meta = make_meta(
        symbol=d.meta.symbol,
        provider=provider,
        adjustment_mode="fully_adjusted_only",
        start=d.meta.requested_start,
        end=d.meta.requested_end,
    )
    return DailyBars(
        meta=meta, bars=bars, dividends=pd.Series(dtype=float), splits=pd.Series(dtype=float)
    )


@pytest.fixture
def app_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        universe=(
            SymbolSpec(ticker="SPY", role="risk", declared_inception=date(1993, 1, 22)),
            SymbolSpec(ticker="BIL", role="defensive", declared_inception=date(2007, 5, 25)),
        ),
        cache_dir=tmp_path / "snapshots",
        reports_dir=tmp_path / "reports",
    )


@pytest.fixture
def oos_enabled_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        universe=(
            SymbolSpec(ticker="SPY", role="risk"),
            SymbolSpec(ticker="BIL", role="defensive"),
        ),
        samples=SampleConfig(),
        oos_access=OOSAccessConfig(enabled=True, reason="unit-test of the gate itself"),
        cache_dir=tmp_path / "snapshots",
        reports_dir=tmp_path / "reports",
    )
