"""Untouched out-of-sample gate.

The charter locks 2022-01-01 -> present as untouched test data. This module
is the single enforcement point: fetch date ranges are clamped and loaded
frames are truncated *before* they reach any research code. Access requires
two independent controls: ``oos_access.enabled: true`` (with a written
reason) in the configuration file, AND an explicit token in the
``QUANTFOLIO_ALLOW_OOS`` environment variable. Either one alone is refused.
"""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import structlog

from quantfolio.config import OOS_ENV_TOKEN, OOS_ENV_VAR, AppConfig, oos_env_authorized

log = structlog.get_logger(__name__)


class OOSAccessError(RuntimeError):
    """Raised when out-of-sample data is requested without dual authorization."""


def oos_authorized(cfg: AppConfig) -> bool:
    """Both the config flag and the environment token must be present."""
    return cfg.oos_access.enabled and oos_env_authorized()


def clamp_fetch_end(cfg: AppConfig, requested_end: date) -> date:
    """Clamp a fetch range so ordinary workflows never download OOS data.

    Returns the last permissible calendar date for the request. Logs when a
    clamp occurs so the audit trail records the original request.
    """
    limit = cfg.samples.oos_start - timedelta(days=1)
    if requested_end <= limit:
        return requested_end
    if oos_authorized(cfg):
        log.warning(
            "oos_fetch_authorized",
            requested_end=str(requested_end),
            oos_start=str(cfg.samples.oos_start),
            reason=cfg.oos_access.reason,
        )
        return requested_end
    log.info(
        "oos_fetch_clamped",
        requested_end=str(requested_end),
        clamped_to=str(limit),
    )
    return limit


def assert_frame_gated(cfg: AppConfig, frame: pd.DataFrame | pd.Series, label: str) -> None:
    """Raise if a time-indexed frame reaches on/after the OOS boundary unauthorized."""
    if len(frame) == 0:
        return
    idx = pd.DatetimeIndex(frame.index)
    last = idx.max()
    boundary = pd.Timestamp(cfg.samples.oos_start)
    if last >= boundary and not oos_authorized(cfg):
        raise OOSAccessError(
            f"{label}: data extends to {last.date()}, on/after the untouched OOS "
            f"boundary {cfg.samples.oos_start}. Set oos_access.enabled with a reason "
            f"in config AND export {OOS_ENV_VAR}={OOS_ENV_TOKEN!r} to authorize."
        )


def truncate_to_gate(cfg: AppConfig, frame: pd.DataFrame) -> pd.DataFrame:
    """Return the frame truncated strictly before the OOS boundary (unless authorized)."""
    if oos_authorized(cfg) or len(frame) == 0:
        return frame
    boundary = pd.Timestamp(cfg.samples.oos_start)
    idx = pd.DatetimeIndex(frame.index)
    return frame.loc[idx < boundary]
