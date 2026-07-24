"""Trading-calendar helpers (exchange_calendars, XNYS by default)."""

from __future__ import annotations

from datetime import date
from functools import lru_cache

import pandas as pd


@lru_cache(maxsize=4)
def _calendar(exchange: str) -> object:
    import exchange_calendars as xcals

    return xcals.get_calendar(exchange)


def expected_sessions(exchange: str, start: date, end: date) -> pd.DatetimeIndex:
    """Trading sessions (tz-naive midnight timestamps) in [start, end]."""
    cal = _calendar(exchange)
    sessions: pd.DatetimeIndex = cal.sessions_in_range(  # type: ignore[attr-defined]
        pd.Timestamp(start), pd.Timestamp(end)
    )
    if sessions.tz is not None:
        sessions = sessions.tz_localize(None)
    return sessions
