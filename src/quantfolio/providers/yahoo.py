"""Yahoo Finance daily-data adapter (direct chart-API client).

Implementation note: the yfinance library (>=1.x) hard-depends on curl_cffi
browser-TLS impersonation, which this environment's egress proxy terminates
(connection reset). This adapter therefore speaks to the public chart API
directly over ``requests`` — a smaller, auditable surface that honors
REQUESTS_CA_BUNDLE/HTTPS_PROXY.

Vendor characteristics (documented, not assumed):
- Endpoint: https://query1.finance.yahoo.com/v8/finance/chart/<sym>
  with period1/period2 (unix seconds), interval=1d, events=div,split,
  includeAdjustedClose=true.
- Returns RAW (unadjusted) OHLCV, a separate ``adjclose`` series, dividend
  cash amounts keyed by ex-date, and split ratios -> supports institutional
  accounting (adjustment_mode="raw_plus_adjusted").
- Timestamps are unix seconds at the exchange session open; the response
  carries ``meta.exchangeTimezoneName`` which we use to derive the
  exchange-local session date. Yahoo data is non-contractual and its
  adjusted series can be silently revised; snapshots pin what we saw.
- Known risk: aggressive IP-level rate limiting (HTTP 429).
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from typing import Any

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

_BASE = "https://query1.finance.yahoo.com/v8/finance/chart/"
_UA = "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0"


class YahooProvider(DataProvider):
    name = "yahoo"

    def __init__(self, cfg: ProvidersConfig | None = None, session: requests.Session | None = None):
        self._cfg = cfg or ProvidersConfig()
        self._session = session or requests.Session()
        self._session.headers.setdefault("User-Agent", _UA)

    def fetch_daily(self, symbol: str, start: date, end: date) -> DailyBars:
        # period2 is exclusive-ish at second granularity; pad one day to
        # include the final session, then trim by date below.
        p1 = int(datetime(start.year, start.month, start.day, tzinfo=UTC).timestamp())
        end_pad = end + timedelta(days=1)
        p2 = int(datetime(end_pad.year, end_pad.month, end_pad.day, tzinfo=UTC).timestamp())
        params: dict[str, Any] = {
            "period1": p1,
            "period2": p2,
            "interval": "1d",
            "events": "div,split",
            "includeAdjustedClose": "true",
        }
        resp = http_get_with_retry(
            self._session,
            _BASE + symbol,
            params=params,
            timeout_s=self._cfg.request_timeout_s,
            max_retries=self._cfg.max_retries,
            backoff_base_s=self._cfg.backoff_base_s,
            provider=self.name,
        )
        try:
            payload = resp.json()
        except ValueError as exc:
            raise ProviderError(f"yahoo:{symbol}: non-JSON response") from exc
        chart = payload.get("chart", {})
        if chart.get("error"):
            raise ProviderError(f"yahoo:{symbol}: API error: {chart['error']}")
        results = chart.get("result") or []
        if not results:
            raise ProviderError(f"yahoo:{symbol}: empty result set")
        result = results[0]
        meta_block = result.get("meta", {})
        tz_name = meta_block.get("exchangeTimezoneName", "America/New_York")
        timestamps = result.get("timestamp")
        if not timestamps:
            raise ProviderError(f"yahoo:{symbol}: no timestamps for {start}..{end}")
        quote = result["indicators"]["quote"][0]
        adj = result["indicators"].get("adjclose", [{}])[0].get("adjclose")

        ts_utc = pd.to_datetime(timestamps, unit="s", utc=True)
        session_dates = ts_utc.tz_convert(tz_name).normalize().tz_localize(None)
        df = pd.DataFrame(
            {
                "open": quote["open"],
                "high": quote["high"],
                "low": quote["low"],
                "close": quote["close"],
                "volume": quote["volume"],
            },
            index=session_dates,
        )
        if adj is not None:
            df["adj_close"] = adj
        # Yahoo occasionally appends an in-progress or duplicate final bar.
        df = df[~df.index.duplicated(keep="first")]
        df = df.loc[(df.index >= pd.Timestamp(start)) & (df.index <= pd.Timestamp(end))]
        # Drop rows that are entirely null (Yahoo emits these for halts).
        df = df.dropna(how="all")
        if df.empty:
            raise ProviderError(f"yahoo:{symbol}: no usable rows for {start}..{end}")
        bars = ensure_canonical_bars(df, self.name, symbol)

        dividends = _events_series(result, "dividends", "amount", tz_name)
        splits = _splits_series(result, tz_name)
        meta = ProviderMeta(
            provider=self.name,
            provider_detail=f"GET {_BASE}<symbol> v8 chart API (raw OHLCV + adjclose + events)",
            symbol=symbol,
            symbol_vendor=symbol,
            requested_start=start,
            requested_end=end,
            actual_start=bars.index.min().date(),
            actual_end=bars.index.max().date(),
            retrieval_ts_utc=utc_now_iso(),
            source_timezone=tz_name,
            adjustment_mode="raw_plus_adjusted",
            request_info={k: str(v) for k, v in params.items()},
        )
        return DailyBars(meta=meta, bars=bars, dividends=dividends, splits=splits)


def _events_series(result: dict[str, Any], key: str, value_field: str, tz: str) -> pd.Series:
    events = (result.get("events") or {}).get(key) or {}
    if not events:
        return pd.Series(dtype=float)
    rows = {_session_date(int(ev["date"]), tz): float(ev[value_field]) for ev in events.values()}
    s = pd.Series(rows, dtype=float).sort_index()
    s.index = pd.DatetimeIndex(s.index)
    return s


def _splits_series(result: dict[str, Any], tz: str) -> pd.Series:
    events = (result.get("events") or {}).get("splits") or {}
    if not events:
        return pd.Series(dtype=float)
    rows = {
        _session_date(int(ev["date"]), tz): float(ev["numerator"]) / float(ev["denominator"])
        for ev in events.values()
    }
    s = pd.Series(rows, dtype=float).sort_index()
    s.index = pd.DatetimeIndex(s.index)
    return s


def _session_date(unix_s: int, tz: str) -> pd.Timestamp:
    return pd.Timestamp(unix_s, unit="s", tz="UTC").tz_convert(tz).normalize().tz_localize(None)
