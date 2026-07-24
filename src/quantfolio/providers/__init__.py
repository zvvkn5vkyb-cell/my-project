"""Provider adapters. Vendor-specific behavior lives here and nowhere else."""

from __future__ import annotations

from quantfolio.config import ProvidersConfig
from quantfolio.providers.base import DailyBars, DataProvider, ProviderError, ProviderMeta
from quantfolio.providers.stooq import StooqProvider
from quantfolio.providers.yahoo import YahooProvider

__all__ = [
    "DailyBars",
    "DataProvider",
    "ProviderError",
    "ProviderMeta",
    "StooqProvider",
    "YahooProvider",
    "make_provider",
]


def make_provider(name: str, cfg: ProvidersConfig) -> DataProvider:
    """Instantiate a provider by configured name."""
    if name == "stooq":
        return StooqProvider(cfg)
    if name == "yahoo":
        return YahooProvider(cfg)
    raise ValueError(f"unknown provider {name!r}")
