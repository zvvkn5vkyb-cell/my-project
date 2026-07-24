"""Untouched-OOS gate: ordinary workflows must be *incapable* of touching
data on/after 2022-01-01; access requires config flag AND environment token."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from quantfolio.config import OOS_ENV_TOKEN, OOS_ENV_VAR, AppConfig
from quantfolio.gate import (
    OOSAccessError,
    assert_frame_gated,
    clamp_fetch_end,
    oos_authorized,
    truncate_to_gate,
)


def _frame_spanning_boundary() -> pd.DataFrame:
    idx = pd.date_range("2021-12-28", "2022-01-05", freq="D")
    return pd.DataFrame({"close": range(len(idx))}, index=idx)


class TestClamp:
    def test_pre_boundary_untouched(self, app_config: AppConfig) -> None:
        assert clamp_fetch_end(app_config, date(2020, 5, 1)) == date(2020, 5, 1)

    def test_post_boundary_clamped(self, app_config: AppConfig) -> None:
        assert clamp_fetch_end(app_config, date(2100, 1, 1)) == date(2021, 12, 31)

    def test_boundary_day_itself_clamped(self, app_config: AppConfig) -> None:
        assert clamp_fetch_end(app_config, date(2022, 1, 1)) == date(2021, 12, 31)

    def test_config_flag_alone_insufficient(
        self, oos_enabled_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv(OOS_ENV_VAR, raising=False)
        assert not oos_authorized(oos_enabled_config)
        assert clamp_fetch_end(oos_enabled_config, date(2023, 6, 1)) == date(2021, 12, 31)

    def test_env_token_alone_insufficient(
        self, app_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(OOS_ENV_VAR, OOS_ENV_TOKEN)
        assert not oos_authorized(app_config)
        assert clamp_fetch_end(app_config, date(2023, 6, 1)) == date(2021, 12, 31)

    def test_wrong_token_insufficient(
        self, oos_enabled_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(OOS_ENV_VAR, "yes")
        assert not oos_authorized(oos_enabled_config)

    def test_dual_authorization_allows(
        self, oos_enabled_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(OOS_ENV_VAR, OOS_ENV_TOKEN)
        assert oos_authorized(oos_enabled_config)
        assert clamp_fetch_end(oos_enabled_config, date(2023, 6, 1)) == date(2023, 6, 1)


class TestFrameGate:
    def test_truncate_removes_oos_rows(
        self, app_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv(OOS_ENV_VAR, raising=False)
        out = truncate_to_gate(app_config, _frame_spanning_boundary())
        assert out.index.max() < pd.Timestamp("2022-01-01")
        assert len(out) == 4  # 12-28..12-31

    def test_assert_raises_on_oos_data(
        self, app_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv(OOS_ENV_VAR, raising=False)
        with pytest.raises(OOSAccessError, match="untouched OOS"):
            assert_frame_gated(app_config, _frame_spanning_boundary(), "test")

    def test_assert_passes_pre_boundary(self, app_config: AppConfig) -> None:
        idx = pd.date_range("2021-01-04", "2021-01-08", freq="D")
        assert_frame_gated(app_config, pd.DataFrame({"close": range(len(idx))}, index=idx), "test")

    def test_authorized_frame_passes(
        self, oos_enabled_config: AppConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(OOS_ENV_VAR, OOS_ENV_TOKEN)
        assert_frame_gated(oos_enabled_config, _frame_spanning_boundary(), "test")
        out = truncate_to_gate(oos_enabled_config, _frame_spanning_boundary())
        assert out.index.max() == pd.Timestamp("2022-01-05")
