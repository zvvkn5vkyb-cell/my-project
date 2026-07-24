from __future__ import annotations

import json
from datetime import UTC, date, datetime
from typing import Any

import pandas as pd
import pytest
import requests

from quantfolio.config import ProvidersConfig
from quantfolio.providers.base import (
    DailyBars,
    DataProvider,
    ProviderError,
    http_get_with_retry,
)
from quantfolio.providers.stooq import StooqProvider
from quantfolio.providers.yahoo import YahooProvider
from tests.conftest import synthetic_daily_bars


class FakeResponse:
    def __init__(self, status_code: int, text: str = "", payload: Any = None):
        self.status_code = status_code
        self.text = text
        self._payload = payload

    def json(self) -> Any:
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


class FakeSession:
    """Scripted requests.Session substitute."""

    def __init__(self, responses: list[FakeResponse | Exception]):
        self.responses = list(responses)
        self.calls: list[tuple[str, dict[str, Any] | None]] = []
        self.headers: dict[str, str] = {}

    def get(self, url: str, params: dict[str, Any] | None = None, timeout: float = 0) -> Any:
        self.calls.append((url, params))
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class TestRetryBehavior:
    def test_recovers_after_transient_429(self) -> None:
        session = FakeSession([FakeResponse(429), FakeResponse(429), FakeResponse(200, "ok")])
        sleeps: list[float] = []
        resp = http_get_with_retry(
            session,  # type: ignore[arg-type]
            "https://x/y",
            max_retries=4,
            backoff_base_s=1.0,
            sleep=sleeps.append,
        )
        assert resp.status_code == 200
        assert sleeps == [1.0, 2.0]  # exponential backoff

    def test_gives_up_after_max_retries(self) -> None:
        session = FakeSession([FakeResponse(429)] * 5)
        with pytest.raises(ProviderError, match="giving up"):
            http_get_with_retry(
                session,  # type: ignore[arg-type]
                "https://x/y",
                max_retries=2,
                backoff_base_s=0.0,
                sleep=lambda _: None,
            )

    def test_non_retryable_status_fails_fast(self) -> None:
        session = FakeSession([FakeResponse(404)])
        with pytest.raises(ProviderError, match="not retryable"):
            http_get_with_retry(session, "https://x/y", sleep=lambda _: None)  # type: ignore[arg-type]
        assert len(session.calls) == 1

    def test_transport_error_retried(self) -> None:
        session = FakeSession([requests.ConnectionError("reset"), FakeResponse(200, "ok")])
        resp = http_get_with_retry(
            session,
            "https://x/y",
            backoff_base_s=0.0,
            sleep=lambda _: None,  # type: ignore[arg-type]
        )
        assert resp.status_code == 200


class TestNoSilentPartialData:
    def test_fetch_universe_raises_if_any_symbol_fails(self) -> None:
        class HalfBroken(DataProvider):
            name = "halfbroken"

            def fetch_daily(self, symbol: str, start: date, end: date) -> DailyBars:
                if symbol == "BIL":
                    raise ProviderError("halfbroken:BIL: nope")
                return synthetic_daily_bars(symbol)

        with pytest.raises(ProviderError, match="refusing to return partial"):
            HalfBroken().fetch_universe(["SPY", "BIL"], date(2020, 1, 2), date(2020, 6, 30))


STOOQ_CSV = """Date,Open,High,Low,Close,Volume
2021-01-04,368.85,370.45,364.82,366.44,110210800
2021-01-05,366.34,369.55,365.86,368.99,66426200
2021-01-06,369.71,372.16,367.66,371.34,107997700
"""


class TestStooqAdapter:
    def _provider(self, responses: list[FakeResponse | Exception]) -> StooqProvider:
        cfg = ProvidersConfig(backoff_base_s=0.001, max_retries=1)
        return StooqProvider(cfg, session=FakeSession(responses))  # type: ignore[arg-type]

    def test_parses_csv(self) -> None:
        p = self._provider([FakeResponse(200, STOOQ_CSV)])
        d = p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 6))
        assert len(d.bars) == 3
        assert d.bars.index[0] == pd.Timestamp("2021-01-04")
        assert d.bars["close"].iloc[0] == pytest.approx(366.44)
        assert d.meta.adjustment_mode == "fully_adjusted_only"
        assert len(d.dividends) == 0
        assert len(d.splits) == 0

    def test_html_challenge_page_rejected(self) -> None:
        """The exact anti-bot interstitial observed live must not parse."""
        p = self._provider([FakeResponse(200, "<!DOCTYPE html><html>verify your browser")])
        with pytest.raises(ProviderError, match="unexpected response"):
            p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 6))

    def test_empty_result_rejected(self) -> None:
        p = self._provider([FakeResponse(200, "Date,Open,High,Low,Close,Volume\n")])
        with pytest.raises(ProviderError, match="empty result"):
            p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 6))


def _yahoo_payload() -> dict[str, Any]:
    # Sessions 2021-01-04/05 at 14:30 UTC == 09:30 America/New_York.
    ts = [
        int(datetime(2021, 1, 4, 14, 30, tzinfo=UTC).timestamp()),
        int(datetime(2021, 1, 5, 14, 30, tzinfo=UTC).timestamp()),
    ]
    div_ts = int(datetime(2021, 1, 5, 14, 30, tzinfo=UTC).timestamp())
    return {
        "chart": {
            "error": None,
            "result": [
                {
                    "meta": {"exchangeTimezoneName": "America/New_York"},
                    "timestamp": ts,
                    "events": {
                        "dividends": {str(div_ts): {"amount": 1.58, "date": div_ts}},
                        "splits": {},
                    },
                    "indicators": {
                        "quote": [
                            {
                                "open": [368.85, 366.34],
                                "high": [370.45, 369.55],
                                "low": [364.82, 365.86],
                                "close": [366.44, 368.99],
                                "volume": [110210800, 66426200],
                            }
                        ],
                        "adjclose": [{"adjclose": [364.11, 368.20]}],
                    },
                }
            ],
        }
    }


class TestYahooAdapter:
    def _provider(self, responses: list[FakeResponse | Exception]) -> YahooProvider:
        cfg = ProvidersConfig(backoff_base_s=0.001, max_retries=1)
        return YahooProvider(cfg, session=FakeSession(responses))  # type: ignore[arg-type]

    def test_parses_chart_payload_with_timezone_normalization(self) -> None:
        p = self._provider([FakeResponse(200, payload=_yahoo_payload())])
        d = p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 5))
        # 14:30 UTC maps to the NY session *date*, tz-naive.
        assert list(d.bars.index) == [pd.Timestamp("2021-01-04"), pd.Timestamp("2021-01-05")]
        assert d.bars.index.tz is None
        assert d.bars["adj_close"].iloc[0] == pytest.approx(364.11)
        assert d.meta.adjustment_mode == "raw_plus_adjusted"
        assert len(d.dividends) == 1
        assert d.dividends.index[0] == pd.Timestamp("2021-01-05")
        assert float(d.dividends.iloc[0]) == pytest.approx(1.58)

    def test_api_error_payload_raises(self) -> None:
        p = self._provider(
            [FakeResponse(200, payload={"chart": {"error": {"code": "Not Found"}, "result": None}})]
        )
        with pytest.raises(ProviderError, match="API error"):
            p.fetch_daily("NOPE", date(2021, 1, 4), date(2021, 1, 5))

    def test_non_json_raises(self) -> None:
        p = self._provider([FakeResponse(200, text="<html>")])
        with pytest.raises(ProviderError, match="non-JSON"):
            p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 5))

    def test_empty_timestamps_raise(self) -> None:
        payload = _yahoo_payload()
        payload["chart"]["result"][0]["timestamp"] = []
        p = self._provider([FakeResponse(200, payload=payload)])
        with pytest.raises(ProviderError, match="no timestamps"):
            p.fetch_daily("SPY", date(2021, 1, 4), date(2021, 1, 5))


def test_fake_payload_is_json_serializable() -> None:
    json.dumps(_yahoo_payload())
