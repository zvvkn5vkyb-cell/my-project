"""Validated configuration models and deterministic config hashing.

All tunable behavior of the platform is declared here and loaded from YAML.
The resolved configuration's canonical hash is stamped into snapshots,
reports, and (later) experiment registry rows.
"""

from __future__ import annotations

import hashlib
import json
import os
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

#: Environment variable that must carry this exact token, in addition to
#: ``oos_access.enabled`` being true in config, before any data on or after
#: the untouched out-of-sample boundary can be fetched or loaded.
OOS_ENV_VAR = "QUANTFOLIO_ALLOW_OOS"
OOS_ENV_TOKEN = "i-am-explicitly-authorizing-oos-access"


class SymbolSpec(BaseModel):
    """One instrument in the configurable universe."""

    model_config = ConfigDict(frozen=True)

    ticker: str = Field(min_length=1, max_length=12)
    role: Literal["risk", "defensive", "cash_proxy"] = "risk"
    #: Declared fund inception date; verified against observed data in the
    #: availability table. ``None`` means "unknown, derive from data".
    declared_inception: date | None = None


class ProvidersConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    #: Candidate canonical research source (selection is empirical; see DECISIONS.md D1).
    canonical: Literal["yahoo", "stooq"] = "yahoo"
    #: Independent total-return cross-check source.
    cross_check: Literal["yahoo", "stooq"] = "stooq"
    request_timeout_s: float = Field(default=30.0, gt=0)
    max_retries: int = Field(default=4, ge=0, le=10)
    backoff_base_s: float = Field(default=2.0, gt=0)

    @model_validator(mode="after")
    def _distinct(self) -> ProvidersConfig:
        if self.canonical == self.cross_check:
            raise ValueError("canonical and cross_check providers must differ")
        return self


class SampleConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    dev_end: date = date(2016, 12, 31)
    val_end: date = date(2021, 12, 31)
    #: Untouched out-of-sample boundary. Data on/after this date is
    #: inaccessible to ordinary development workflows (see gate.py).
    oos_start: date = date(2022, 1, 1)

    @model_validator(mode="after")
    def _ordered(self) -> SampleConfig:
        if not (self.dev_end < self.val_end < self.oos_start):
            raise ValueError("require dev_end < val_end < oos_start")
        return self


class OOSAccessConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    #: Both this flag AND the environment token must be set to touch OOS data.
    enabled: bool = False
    reason: str = ""

    @model_validator(mode="after")
    def _reason_required(self) -> OOSAccessConfig:
        if self.enabled and not self.reason.strip():
            raise ValueError("oos_access.enabled requires a written reason")
        return self


class CalendarConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    exchange: str = "XNYS"
    timezone: str = "America/New_York"


class ValidationConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    #: Consecutive identical closes before a stale-price warning.
    stale_close_run: int = Field(default=7, ge=2)
    #: |daily return| above this is flagged for review (WARN) unless explained
    #: by a corporate action.
    extreme_return_warn: float = Field(default=0.20, gt=0)
    #: |daily return| above this with no corporate action is an ERROR.
    extreme_return_error: float = Field(default=0.45, gt=0)
    #: Max dividend as a fraction of prior close before ERROR.
    max_dividend_yield: float = Field(default=0.20, gt=0)
    #: Tolerance (in return units) for the adjusted-vs-raw total-return
    #: identity on a single day.
    adjustment_identity_tol: float = Field(default=5e-4, gt=0)
    #: Missing expected sessions -> ERROR when count exceeds this.
    max_missing_sessions: int = Field(default=0, ge=0)
    #: Cross-provider reconciliation: per-day total-return difference tolerance.
    recon_daily_tol: float = Field(default=0.0025, gt=0)
    #: Fraction of common days allowed to exceed recon_daily_tol.
    recon_max_breach_frac: float = Field(default=0.005, ge=0)
    #: Any single-day cross-provider difference above this fails outright.
    recon_hard_cap: float = Field(default=0.02, gt=0)
    #: Declared-vs-observed inception mismatch tolerance, in calendar days.
    inception_tolerance_days: int = Field(default=10, ge=0)


class LoggingConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    fmt: Literal["console", "json"] = "console"


class AppConfig(BaseModel):
    """Root configuration object."""

    model_config = ConfigDict(frozen=True)

    universe: tuple[SymbolSpec, ...]
    providers: ProvidersConfig = ProvidersConfig()
    samples: SampleConfig = SampleConfig()
    oos_access: OOSAccessConfig = OOSAccessConfig()
    calendar: CalendarConfig = CalendarConfig()
    validation: ValidationConfig = ValidationConfig()
    logging: LoggingConfig = LoggingConfig()
    cache_dir: Path = Path("data/snapshots")
    reports_dir: Path = Path("reports")
    random_seed: int = 20260724

    @model_validator(mode="after")
    def _universe_sane(self) -> AppConfig:
        tickers = [s.ticker for s in self.universe]
        if len(tickers) != len(set(tickers)):
            raise ValueError("duplicate tickers in universe")
        if not any(s.role == "defensive" for s in self.universe):
            raise ValueError("universe must contain exactly one defensive asset")
        return self

    @property
    def tickers(self) -> list[str]:
        return [s.ticker for s in self.universe]

    def symbol(self, ticker: str) -> SymbolSpec:
        for s in self.universe:
            if s.ticker == ticker:
                return s
        raise KeyError(ticker)


def load_config(path: str | Path) -> AppConfig:
    """Load and validate the YAML configuration file."""
    raw = yaml.safe_load(Path(path).read_text())
    if not isinstance(raw, dict):
        raise ValueError(f"config file {path} did not parse to a mapping")
    return AppConfig.model_validate(raw)


def config_hash(cfg: AppConfig) -> str:
    """Deterministic sha256 over the canonical JSON of the resolved config."""
    payload = json.dumps(
        json.loads(cfg.model_dump_json()), sort_keys=True, separators=(",", ":")
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def oos_env_authorized() -> bool:
    """True only when the process environment carries the explicit OOS token."""
    return os.environ.get(OOS_ENV_VAR, "") == OOS_ENV_TOKEN
