"""Per-instrument data-quality checks.

Every check returns a list of ``ValidationIssue``. ERROR issues fail
validation (and, downstream, must prevent order generation — fail closed);
WARN issues require human review but do not block. Checks never repair
data: a vendor problem is reported, not patched.

Extreme moves are classified, not blanket-rejected: a large raw-price move
on a split or ex-dividend date is expected mechanics; a large move without
any corporate action is flagged for review (WARN) and only becomes an ERROR
above a much higher threshold that no genuine one-day ETF move in this
universe should reach.
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from typing import Any, cast

import numpy as np
import pandas as pd

from quantfolio.config import ValidationConfig
from quantfolio.providers.base import DailyBars


class Severity(enum.StrEnum):
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"


@dataclass(frozen=True)
class ValidationIssue:
    severity: Severity
    code: str
    symbol: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationResult:
    symbol: str
    issues: list[ValidationIssue]

    @property
    def status(self) -> str:
        if any(i.severity == Severity.ERROR for i in self.issues):
            return "fail"
        if any(i.severity == Severity.WARN for i in self.issues):
            return "warn"
        return "pass"


def _dates(idx: pd.Index) -> list[str]:
    return [str(pd.Timestamp(t).date()) for t in idx]


def check_schema(d: DailyBars) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    required = ["open", "high", "low", "close", "volume"]
    missing = [c for c in required if c not in d.bars.columns]
    if missing:
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "schema_missing_columns",
                d.meta.symbol,
                f"missing columns {missing}",
            )
        )
        return issues
    non_numeric = [c for c in d.bars.columns if not pd.api.types.is_numeric_dtype(d.bars[c])]
    if non_numeric:
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "schema_non_numeric",
                d.meta.symbol,
                f"non-numeric columns {non_numeric}",
            )
        )
    if not isinstance(d.bars.index, pd.DatetimeIndex):
        issues.append(
            ValidationIssue(
                Severity.ERROR, "schema_bad_index", d.meta.symbol, "index is not a DatetimeIndex"
            )
        )
    return issues


def check_index_integrity(d: DailyBars) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    idx = d.bars.index
    dupes = idx[idx.duplicated()]
    if len(dupes):
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "duplicate_dates",
                d.meta.symbol,
                f"{len(dupes)} duplicated dates",
                {"dates": _dates(dupes.unique())},
            )
        )
    if not idx.is_monotonic_increasing:
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "non_monotonic_dates",
                d.meta.symbol,
                "index is not sorted ascending",
            )
        )
    return issues


def check_price_sanity(d: DailyBars) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    b = d.bars
    prices = b[["open", "high", "low", "close"]]
    nonpos = prices[(prices <= 0).any(axis=1)].index
    if len(nonpos):
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "nonpositive_prices",
                d.meta.symbol,
                f"{len(nonpos)} rows with non-positive prices",
                {"dates": _dates(nonpos[:20])},
            )
        )
    if "volume" in b and (b["volume"].dropna() < 0).any():
        bad = b.index[b["volume"] < 0]
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "negative_volume",
                d.meta.symbol,
                f"{len(bad)} rows with negative volume",
                {"dates": _dates(bad[:20])},
            )
        )
    bad_rel = b[
        (b["high"] < b["low"])
        | (b["open"] > b["high"])
        | (b["open"] < b["low"])
        | (b["close"] > b["high"])
        | (b["close"] < b["low"])
    ].index
    if len(bad_rel):
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "bad_ohlc_relation",
                d.meta.symbol,
                f"{len(bad_rel)} rows violate low<=open,close<=high",
                {"dates": _dates(bad_rel[:20])},
            )
        )
    return issues


def check_missing_sessions(
    d: DailyBars, expected: pd.DatetimeIndex, cfg: ValidationConfig
) -> list[ValidationIssue]:
    if len(d.bars) == 0:
        return [ValidationIssue(Severity.ERROR, "empty_series", d.meta.symbol, "no rows")]
    span = expected[(expected >= d.bars.index.min()) & (expected <= d.bars.index.max())]
    missing = span.difference(d.bars.index)
    extra = d.bars.index.difference(span)
    issues: list[ValidationIssue] = []
    if len(missing):
        sev = Severity.ERROR if len(missing) > cfg.max_missing_sessions else Severity.WARN
        issues.append(
            ValidationIssue(
                sev,
                "missing_sessions",
                d.meta.symbol,
                f"{len(missing)} expected sessions absent",
                {"dates": _dates(missing[:20]), "count": len(missing)},
            )
        )
    if len(extra):
        issues.append(
            ValidationIssue(
                Severity.WARN,
                "unexpected_sessions",
                d.meta.symbol,
                f"{len(extra)} dates outside the exchange calendar",
                {"dates": _dates(extra[:20])},
            )
        )
    return issues


def check_zero_volume(d: DailyBars) -> list[ValidationIssue]:
    if "volume" not in d.bars or d.bars["volume"].isna().all():
        return [
            ValidationIssue(
                Severity.WARN, "no_volume_data", d.meta.symbol, "provider supplies no volume"
            )
        ]
    zeros = d.bars.index[d.bars["volume"] == 0]
    if len(zeros):
        return [
            ValidationIssue(
                Severity.WARN,
                "zero_volume_days",
                d.meta.symbol,
                f"{len(zeros)} zero-volume sessions",
                {"dates": _dates(zeros[:20]), "count": len(zeros)},
            )
        ]
    return []


def check_stale_prices(d: DailyBars, cfg: ValidationConfig) -> list[ValidationIssue]:
    close = d.bars["close"]
    if len(close) < cfg.stale_close_run:
        return []
    same = close.eq(close.shift())
    run = same.groupby((~same).cumsum()).cumsum()
    worst = int(run.max()) + 1 if len(run) else 1
    if worst >= cfg.stale_close_run:
        at = run.idxmax()
        return [
            ValidationIssue(
                Severity.WARN,
                "stale_prices",
                d.meta.symbol,
                f"{worst} consecutive identical closes ending {pd.Timestamp(at).date()}",
                {"run_length": worst},
            )
        ]
    return []


def check_extreme_returns(d: DailyBars, cfg: ValidationConfig) -> list[ValidationIssue]:
    """Classify large raw-price moves against known corporate actions."""
    close = d.bars["close"]
    ret = close.pct_change()
    issues: list[ValidationIssue] = []
    event_dates = set(d.dividends.index) | set(d.splits.index)
    for ts_raw, r in ret[ret.abs() >= cfg.extreme_return_warn].items():
        ts = cast(pd.Timestamp, ts_raw)
        if ts in d.splits.index:
            ratio = float(d.splits.loc[ts])
            implied = 1.0 / ratio - 1.0
            ok = abs((1.0 + r) * ratio - 1.0) < 0.15  # move consistent with split mechanics
            issues.append(
                ValidationIssue(
                    Severity.INFO if ok else Severity.ERROR,
                    "split_day_move" if ok else "split_day_move_inconsistent",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: raw return {r:+.1%} on {ratio:g}:1 split "
                    f"(mechanical expectation {implied:+.1%})",
                    {"date": str(pd.Timestamp(ts).date()), "return": float(r), "ratio": ratio},
                )
            )
        elif ts in event_dates:
            issues.append(
                ValidationIssue(
                    Severity.WARN,
                    "extreme_return_on_event_day",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: return {r:+.1%} on ex-dividend day",
                    {"date": str(pd.Timestamp(ts).date()), "return": float(r)},
                )
            )
        else:
            sev = Severity.ERROR if abs(r) >= cfg.extreme_return_error else Severity.WARN
            issues.append(
                ValidationIssue(
                    sev,
                    "extreme_return",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: return {r:+.1%} with no corporate action",
                    {"date": str(pd.Timestamp(ts).date()), "return": float(r)},
                )
            )
    return issues


def check_splits(d: DailyBars) -> list[ValidationIssue]:
    """Raw close should gap by ~1/ratio across a split date."""
    issues: list[ValidationIssue] = []
    close = d.bars["close"]
    for ts_raw, ratio in d.splits.items():
        ts = cast(pd.Timestamp, ts_raw)
        ratio_f = float(ratio)
        if ratio_f <= 0:
            issues.append(
                ValidationIssue(
                    Severity.ERROR,
                    "bad_split_ratio",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: ratio {ratio_f}",
                )
            )
            continue
        if ts not in close.index:
            issues.append(
                ValidationIssue(
                    Severity.WARN,
                    "split_off_session",
                    d.meta.symbol,
                    f"split dated {pd.Timestamp(ts).date()} not a bar date",
                )
            )
            continue
        pos = close.index.get_loc(ts)
        if not isinstance(pos, int | np.integer) or pos == 0:
            continue
        prev = float(close.iloc[int(pos) - 1])
        cur = float(close.iloc[int(pos)])
        implied = prev / cur
        if not (0.8 * ratio_f <= implied <= 1.25 * ratio_f):
            issues.append(
                ValidationIssue(
                    Severity.ERROR,
                    "split_price_inconsistent",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: declared {ratio_f:g}:1 but "
                    f"close ratio implies {implied:.2f}:1",
                    {"declared": ratio_f, "implied": implied},
                )
            )
    return issues


def check_dividends(d: DailyBars, cfg: ValidationConfig) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if len(d.dividends) == 0:
        return issues
    if d.dividends.index.duplicated().any():
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "duplicate_dividends",
                d.meta.symbol,
                "duplicated ex-dates in dividend record",
            )
        )
    if (d.dividends <= 0).any():
        issues.append(
            ValidationIssue(
                Severity.ERROR,
                "nonpositive_dividend",
                d.meta.symbol,
                "dividend amounts must be positive",
            )
        )
    close = d.bars["close"]
    for ts_raw, amt in d.dividends.items():
        ts = cast(pd.Timestamp, ts_raw)
        if ts not in close.index:
            issues.append(
                ValidationIssue(
                    Severity.WARN,
                    "dividend_off_session",
                    d.meta.symbol,
                    f"ex-date {pd.Timestamp(ts).date()} not a bar date",
                )
            )
            continue
        pos = close.index.get_loc(ts)
        if not isinstance(pos, int | np.integer) or pos == 0:
            continue
        prev = float(close.iloc[int(pos) - 1])
        y = float(amt) / prev
        if y > cfg.max_dividend_yield:
            issues.append(
                ValidationIssue(
                    Severity.ERROR,
                    "implausible_dividend",
                    d.meta.symbol,
                    f"{pd.Timestamp(ts).date()}: dividend {float(amt):.4f} is "
                    f"{y:.1%} of prior close",
                    {"yield": y},
                )
            )
    return issues


def check_adjustment_consistency(d: DailyBars, cfg: ValidationConfig) -> list[ValidationIssue]:
    """Verify the total-return identity between raw+dividends and adj_close.

    For every day t: adj_close_t/adj_close_{t-1} should equal
    (close_t * cumsplit_t + div_t) / (close_{t-1} * cumsplit_{t-1}) — with
    splits expressed via the raw-price gap itself, this reduces to
    adj_ret_t == (close_t*split_t + div_t)/close_{t-1} - 1 on event days and
    adj_ret_t == raw_ret_t elsewhere. A violation on a non-event day means
    the vendor's adjusted series embeds something we cannot account for; a
    violation on an ex-div day catches double- or mis-counted dividends.
    """
    if "adj_close" not in d.bars.columns:
        return [
            ValidationIssue(
                Severity.INFO,
                "no_adjusted_series",
                d.meta.symbol,
                "provider supplies no separate adjusted close",
            )
        ]
    b = d.bars
    adj_ret = b["adj_close"].pct_change()
    close = b["close"]
    div = d.dividends.reindex(b.index).fillna(0.0)
    split = d.splits.reindex(b.index).fillna(1.0)
    total_ret = (close * split + div) / close.shift(1) - 1.0
    diff = (adj_ret - total_ret).abs()
    bad = diff[diff > cfg.adjustment_identity_tol].dropna()
    issues: list[ValidationIssue] = []
    if len(bad):
        worst = float(bad.max())
        issues.append(
            ValidationIssue(
                Severity.ERROR if worst > 10 * cfg.adjustment_identity_tol else Severity.WARN,
                "adjusted_raw_identity_violation",
                d.meta.symbol,
                f"{len(bad)} days where adjusted returns disagree with raw+dividend "
                f"total returns (max diff {worst:.2e}); possible double-counted or "
                f"missing distributions",
                {"dates": _dates(bad.index[:20]), "max_diff": worst, "count": len(bad)},
            )
        )
    return issues


def check_inception(
    d: DailyBars, declared: pd.Timestamp | None, cfg: ValidationConfig
) -> list[ValidationIssue]:
    if declared is None or len(d.bars) == 0:
        return []
    observed = pd.Timestamp(d.bars.index.min())
    gap = abs((observed - declared).days)
    requested = pd.Timestamp(d.meta.requested_start)
    # Only meaningful when we asked for history back beyond the declared inception.
    if requested > declared:
        return []
    if gap > cfg.inception_tolerance_days:
        return [
            ValidationIssue(
                Severity.WARN,
                "inception_mismatch",
                d.meta.symbol,
                f"declared inception {declared.date()} but first data "
                f"{observed.date()} ({gap} days apart)",
                {"declared": str(declared.date()), "observed": str(observed.date())},
            )
        ]
    return []


def validate_daily_bars(
    d: DailyBars,
    expected_sessions: pd.DatetimeIndex,
    cfg: ValidationConfig,
    declared_inception: pd.Timestamp | None = None,
) -> ValidationResult:
    """Run the full per-instrument check battery."""
    issues: list[ValidationIssue] = []
    issues += check_schema(d)
    if any(i.code.startswith("schema") for i in issues):
        return ValidationResult(d.meta.symbol, issues)
    issues += check_index_integrity(d)
    issues += check_price_sanity(d)
    issues += check_missing_sessions(d, expected_sessions, cfg)
    issues += check_zero_volume(d)
    issues += check_stale_prices(d, cfg)
    issues += check_extreme_returns(d, cfg)
    issues += check_splits(d)
    issues += check_dividends(d, cfg)
    issues += check_adjustment_consistency(d, cfg)
    issues += check_inception(d, declared_inception, cfg)
    return ValidationResult(d.meta.symbol, issues)


def total_return_series(d: DailyBars) -> pd.Series:
    """Provider-appropriate daily total-return series for reconciliation.

    raw_plus_adjusted -> raw close + splits + dividends (institutional
    construction); fully_adjusted_only -> vendor adjusted close returns.
    Never mixes adjusted prices with separately credited dividends.
    """
    if d.meta.adjustment_mode == "raw_plus_adjusted":
        close = d.bars["close"]
        div = d.dividends.reindex(d.bars.index).fillna(0.0)
        split = d.splits.reindex(d.bars.index).fillna(1.0)
        ret = (close * split + div) / close.shift(1) - 1.0
    else:
        ret = d.bars["close"].pct_change()
    out = ret.dropna()
    return out.astype(np.float64)
