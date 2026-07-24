"""Data-driven instrument availability and simulation eligibility.

No pre-inception histories are synthesized; the tradable universe at any
historical date contains only instruments genuinely available then. The
availability table produced here is the verified record demanded before
freezing sample boundaries (DECISIONS.md D6/D7).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import pandas as pd

from quantfolio.config import AppConfig
from quantfolio.providers.base import DailyBars


@dataclass(frozen=True)
class AvailabilityRow:
    symbol: str
    declared_inception: str | None
    first_raw_price: str | None
    first_adjusted_price: str | None
    first_dividend: str | None
    first_nonzero_volume: str | None
    last_date: str | None
    n_rows: int
    n_missing_sessions: int
    #: First date the instrument may be traded in simulation: the first
    #: observed data date (never earlier than genuine availability).
    eligible_from: str | None


def availability_row(
    d: DailyBars, declared: pd.Timestamp | None, n_missing_sessions: int
) -> AvailabilityRow:
    b = d.bars
    first = b.index.min() if len(b) else None
    adj_first = None
    if "adj_close" in b.columns:
        adj_notna = b["adj_close"].dropna()
        adj_first = adj_notna.index.min() if len(adj_notna) else None
    vol_first = None
    if "volume" in b.columns:
        nz = b["volume"][b["volume"] > 0]
        vol_first = nz.index.min() if len(nz) else None
    div_first = d.dividends.index.min() if len(d.dividends) else None

    def _s(ts: Any) -> str | None:
        if ts is None or pd.isna(ts):
            return None
        return str(pd.Timestamp(ts).date())

    return AvailabilityRow(
        symbol=d.meta.symbol,
        declared_inception=_s(declared) if declared is not None else None,
        first_raw_price=_s(first),
        first_adjusted_price=_s(adj_first),
        first_dividend=_s(div_first),
        first_nonzero_volume=_s(vol_first),
        last_date=_s(b.index.max()) if len(b) else None,
        n_rows=len(b),
        n_missing_sessions=n_missing_sessions,
        eligible_from=_s(first),
    )


def availability_table(
    data: dict[str, DailyBars],
    cfg: AppConfig,
    missing_sessions: dict[str, int],
) -> pd.DataFrame:
    rows = []
    for sym in sorted(data):
        spec = cfg.symbol(sym)
        declared = pd.Timestamp(spec.declared_inception) if spec.declared_inception else None
        rows.append(asdict(availability_row(data[sym], declared, missing_sessions.get(sym, 0))))
    return pd.DataFrame(rows).set_index("symbol")


def eligible_at(table: pd.DataFrame, symbol: str, on: pd.Timestamp) -> bool:
    """True iff the instrument is genuinely tradable in simulation on `on`."""
    if symbol not in table.index:
        return False
    e: Any = table.loc[symbol, "eligible_from"]
    if e is None or pd.isna(e):
        return False
    return bool(pd.Timestamp(str(e)) <= on)
