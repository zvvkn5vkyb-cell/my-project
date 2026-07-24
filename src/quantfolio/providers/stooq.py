"""Stooq daily-data adapter.

Vendor characteristics (documented, not assumed):
- Endpoint: https://stooq.com/q/d/l/?s=<sym>.us&d1=YYYYMMDD&d2=YYYYMMDD&i=d
  returning CSV ``Date,Open,High,Low,Close,Volume``.
- US ETF prices are delivered ALREADY ADJUSTED for splits and dividends
  (total-return style). Stooq exposes no raw prices and no separate
  dividend/split records through this endpoint.
- Consequence: this source CANNOT support institutional execution
  accounting. Its role here is an independent total-return / price-movement
  cross-check (adjustment_mode="fully_adjusted_only").
- Dates are exchange-local session dates (US Eastern sessions), no time
  component. Licensing: free for personal use; redistribution restricted —
  cached snapshots stay local and are gitignored.
"""

from __future__ import annotations

import io
from datetime import date

import pandas as pd
import requests

from quantfolio.config import ProvidersConfig
from quantfolio.providers.base import (
    DailyBars,
    DataProvider,
    ProviderError,
    ProviderMeta,
    ensure_canonical_bars,
    http_get_with_retry,
    utc_now_iso,
)

_URL = "https://stooq.com/q/d/l/"


class StooqProvider(DataProvider):
    name = "stooq"

    def __init__(self, cfg: ProvidersConfig | None = None, session: requests.Session | None = None):
        self._cfg = cfg or ProvidersConfig()
        self._session = session or requests.Session()

    def _vendor_symbol(self, symbol: str) -> str:
        return f"{symbol.lower()}.us"

    def fetch_daily(self, symbol: str, start: date, end: date) -> DailyBars:
        vsym = self._vendor_symbol(symbol)
        params = {
            "s": vsym,
            "d1": start.strftime("%Y%m%d"),
            "d2": end.strftime("%Y%m%d"),
            "i": "d",
        }
        resp = http_get_with_retry(
            self._session,
            _URL,
            params=params,
            timeout_s=self._cfg.request_timeout_s,
            max_retries=self._cfg.max_retries,
            backoff_base_s=self._cfg.backoff_base_s,
            provider=self.name,
        )
        text = resp.text
        if not text.lstrip().startswith("Date"):
            raise ProviderError(f"stooq:{symbol}: unexpected response (first bytes: {text[:60]!r})")
        df = pd.read_csv(io.StringIO(text))
        if df.empty:
            raise ProviderError(f"stooq:{symbol}: empty result for {start}..{end}")
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.set_index("Date")
        df.columns = [c.lower() for c in df.columns]
        if "volume" not in df.columns:
            df["volume"] = float("nan")
        bars = ensure_canonical_bars(df, self.name, symbol)
        meta = ProviderMeta(
            provider=self.name,
            provider_detail=f"GET {_URL} (CSV, split+dividend adjusted)",
            symbol=symbol,
            symbol_vendor=vsym,
            requested_start=start,
            requested_end=end,
            actual_start=bars.index.min().date() if len(bars) else None,
            actual_end=bars.index.max().date() if len(bars) else None,
            retrieval_ts_utc=utc_now_iso(),
            source_timezone="America/New_York",
            adjustment_mode="fully_adjusted_only",
            request_info=dict(params),
        )
        return DailyBars(
            meta=meta,
            bars=bars,
            dividends=pd.Series(dtype=float),
            splits=pd.Series(dtype=float),
        )
