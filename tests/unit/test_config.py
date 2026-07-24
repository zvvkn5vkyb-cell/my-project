from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from quantfolio.config import (
    AppConfig,
    OOSAccessConfig,
    ProvidersConfig,
    SampleConfig,
    SymbolSpec,
    config_hash,
)


def _universe() -> tuple[SymbolSpec, ...]:
    return (
        SymbolSpec(ticker="SPY", role="risk"),
        SymbolSpec(ticker="BIL", role="defensive"),
    )


class TestConfigValidation:
    def test_duplicate_tickers_rejected(self) -> None:
        with pytest.raises(ValidationError, match="duplicate"):
            AppConfig(
                universe=(
                    SymbolSpec(ticker="SPY"),
                    SymbolSpec(ticker="SPY"),
                    SymbolSpec(ticker="BIL", role="defensive"),
                )
            )

    def test_defensive_asset_required(self) -> None:
        with pytest.raises(ValidationError, match="defensive"):
            AppConfig(universe=(SymbolSpec(ticker="SPY"),))

    def test_sample_ordering_enforced(self) -> None:
        with pytest.raises(ValidationError, match="dev_end < val_end"):
            SampleConfig(
                dev_end=date(2021, 12, 31),
                val_end=date(2016, 12, 31),
                oos_start=date(2022, 1, 1),
            )

    def test_oos_enable_requires_reason(self) -> None:
        with pytest.raises(ValidationError, match="reason"):
            OOSAccessConfig(enabled=True, reason="  ")

    def test_same_provider_both_roles_rejected(self) -> None:
        with pytest.raises(ValidationError, match="must differ"):
            ProvidersConfig(canonical="stooq", cross_check="stooq")


class TestConfigHash:
    def test_deterministic(self) -> None:
        a = AppConfig(universe=_universe())
        b = AppConfig(universe=_universe())
        assert config_hash(a) == config_hash(b)
        assert len(config_hash(a)) == 64

    def test_sensitive_to_any_change(self) -> None:
        a = AppConfig(universe=_universe())
        b = AppConfig(universe=_universe(), random_seed=1)
        assert config_hash(a) != config_hash(b)
