"""Provider-neutral market-data interface.

All vendor-specific behavior (endpoints, schemas, timezones, adjustment
conventions) is isolated inside adapters implementing ``DataProvider``.
Research, validation, snapshot, and (later) backtest layers consume only
``DailyBars`` and never import an adapter directly.
"""

from __future__ import annotations

import abc
import time
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any, Literal

import pandas as pd
import requests
import structlog

log = structlog.get_logger(__name__)

#: Canonical bar columns, in canonical order. ``adj_close`` is optional and
#: present only when the vendor supplies an adjusted series.
BAR_COLUMNS = ("open", "high", "low", "close", "volume")

AdjustmentMode = Literal[
    # Raw tradable prices plus a separate vendor adjusted-close column,
    # dividends, and splits (institutional accounting is possible).
    "raw_plus_adjusted",
    # Vendor pre-adjusts OHLC for splits and dividends; no raw prices or
    # separate corporate-action records (usable as a total-return cross-check
    # only; NOT usable for execution accounting).
    "fully_adjusted_only",
]


class ProviderError(RuntimeError):
    """A provider request failed after retries. No partial data is returned."""


@dataclass(frozen=True)
class ProviderMeta:
    provider: str
    provider_detail: str  # endpoint/library identification for reproducibility
    symbol: str
    symbol_vendor: str  # vendor-native symbol spelling, e.g. "spy.us"
    requested_start: date
    requested_end: date
    actual_start: date | None
    actual_end: date | None
    retrieval_ts_utc: str  # ISO-8601, UTC
    source_timezone: str  # timezone the vendor reported / documented
    adjustment_mode: AdjustmentMode
    request_info: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class DailyBars:
    """One instrument's daily history in canonical form.

    ``bars``: DatetimeIndex of tz-naive session dates (exchange-local),
    strictly the vendor's data normalized in *representation* only — values
    are never repaired or altered.
    """

    meta: ProviderMeta
    bars: pd.DataFrame  # columns: open high low close volume [adj_close]
    dividends: pd.Series  # ex-date -> cash amount; empty if none/unsupported
    splits: pd.Series  # date -> ratio (new/old); empty if none/unsupported


class DataProvider(abc.ABC):
    """Abstract daily-data provider."""

    name: str

    @abc.abstractmethod
    def fetch_daily(self, symbol: str, start: date, end: date) -> DailyBars:
        """Fetch one symbol's daily history. Raises ProviderError on failure."""

    def fetch_universe(self, symbols: list[str], start: date, end: date) -> dict[str, DailyBars]:
        """Fetch all symbols or fail — never return a silent partial universe."""
        out: dict[str, DailyBars] = {}
        failures: dict[str, str] = {}
        for sym in symbols:
            try:
                out[sym] = self.fetch_daily(sym, start, end)
            except ProviderError as exc:  # collect, then fail loudly
                failures[sym] = str(exc)
        if failures:
            raise ProviderError(
                f"{self.name}: {len(failures)}/{len(symbols)} symbols failed; "
                f"refusing to return partial data: {failures}"
            )
        return out


def utc_now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def http_get_with_retry(
    session: requests.Session,
    url: str,
    *,
    params: dict[str, Any] | None = None,
    timeout_s: float = 30.0,
    max_retries: int = 4,
    backoff_base_s: float = 2.0,
    provider: str = "?",
    sleep: Any = time.sleep,
) -> requests.Response:
    """GET with exponential backoff. Retries 429/5xx and transport errors.

    Raises ProviderError once retries are exhausted; never returns a bad
    response, so callers cannot accidentally parse an error body.
    """
    attempt = 0
    while True:
        err: str
        try:
            resp = session.get(url, params=params, timeout=timeout_s)
            if resp.status_code == 200:
                return resp
            if resp.status_code in (429, 500, 502, 503, 504):
                err = f"HTTP {resp.status_code}"
            else:
                raise ProviderError(
                    f"{provider}: HTTP {resp.status_code} for {url} (not retryable)"
                )
        except requests.RequestException as exc:
            err = f"{type(exc).__name__}: {exc}"
        if attempt >= max_retries:
            raise ProviderError(
                f"{provider}: giving up on {url} after {attempt + 1} attempts ({err})"
            )
        delay = backoff_base_s * (2**attempt)
        log.warning(
            "provider_retry",
            provider=provider,
            url=url,
            attempt=attempt + 1,
            error=err,
            delay_s=delay,
        )
        sleep(delay)
        attempt += 1


def ensure_canonical_bars(df: pd.DataFrame, provider: str, symbol: str) -> pd.DataFrame:
    """Enforce the canonical representation contract on adapter output.

    Representation only: sorted unique tz-naive DatetimeIndex, canonical
    column order, float64 prices / int64-capable volume. Values are not
    modified beyond dtype coercion.
    """
    missing = [c for c in BAR_COLUMNS if c not in df.columns]
    if missing:
        raise ProviderError(f"{provider}:{symbol}: missing columns {missing}")
    idx = pd.DatetimeIndex(df.index)
    if idx.tz is not None:
        raise ProviderError(f"{provider}:{symbol}: adapter must deliver tz-naive session dates")
    df = df.sort_index()
    ordered = [c for c in (*BAR_COLUMNS, "adj_close") if c in df.columns]
    df = df[ordered]
    for col in ordered:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df
