"""Cross-provider reconciliation of daily total returns.

Neither provider is assumed correct: the report states differences
symmetrically. Material discrepancies FAIL (nonzero exit downstream) and
produce both a machine-readable JSON report and a human-readable summary.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from quantfolio.config import ValidationConfig
from quantfolio.providers.base import DailyBars
from quantfolio.validation.checks import total_return_series


@dataclass(frozen=True)
class SymbolReconciliation:
    symbol: str
    provider_a: str
    provider_b: str
    n_days_a: int
    n_days_b: int
    n_common: int
    dates_only_in_a: int
    dates_only_in_b: int
    mean_abs_diff: float
    max_abs_diff: float
    max_abs_diff_date: str | None
    n_breaches: int
    breach_frac: float
    breach_dates: list[str]
    status: str  # "pass" | "fail" | "no_overlap"
    reasons: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ReconciliationReport:
    provider_a: str
    provider_b: str
    tolerance_daily: float
    max_breach_frac: float
    hard_cap: float
    symbols: list[SymbolReconciliation]

    @property
    def status(self) -> str:
        return "pass" if all(s.status == "pass" for s in self.symbols) else "fail"


def reconcile_symbol(a: DailyBars, b: DailyBars, cfg: ValidationConfig) -> SymbolReconciliation:
    ra = total_return_series(a)
    rb = total_return_series(b)
    common = ra.index.intersection(rb.index)
    only_a = len(ra.index.difference(rb.index))
    only_b = len(rb.index.difference(ra.index))
    if len(common) == 0:
        return SymbolReconciliation(
            symbol=a.meta.symbol,
            provider_a=a.meta.provider,
            provider_b=b.meta.provider,
            n_days_a=len(ra),
            n_days_b=len(rb),
            n_common=0,
            dates_only_in_a=only_a,
            dates_only_in_b=only_b,
            mean_abs_diff=float("nan"),
            max_abs_diff=float("nan"),
            max_abs_diff_date=None,
            n_breaches=0,
            breach_frac=float("nan"),
            breach_dates=[],
            status="no_overlap",
            reasons=["no overlapping dates"],
        )
    diff = (ra.loc[common] - rb.loc[common]).abs()
    breaches = diff[diff > cfg.recon_daily_tol]
    breach_frac = len(breaches) / len(common)
    max_diff = float(diff.max())
    reasons: list[str] = []
    if max_diff > cfg.recon_hard_cap:
        reasons.append(
            f"single-day difference {max_diff:.4f} exceeds hard cap {cfg.recon_hard_cap}"
        )
    if breach_frac > cfg.recon_max_breach_frac:
        reasons.append(
            f"{len(breaches)} days ({breach_frac:.2%}) exceed daily tolerance "
            f"{cfg.recon_daily_tol} (allowed {cfg.recon_max_breach_frac:.2%})"
        )
    status = "fail" if reasons else "pass"
    return SymbolReconciliation(
        symbol=a.meta.symbol,
        provider_a=a.meta.provider,
        provider_b=b.meta.provider,
        n_days_a=len(ra),
        n_days_b=len(rb),
        n_common=len(common),
        dates_only_in_a=only_a,
        dates_only_in_b=only_b,
        mean_abs_diff=float(diff.mean()),
        max_abs_diff=max_diff,
        max_abs_diff_date=str(pd.Timestamp(diff.idxmax()).date()),
        n_breaches=len(breaches),
        breach_frac=breach_frac,
        breach_dates=[str(pd.Timestamp(t).date()) for t in breaches.index[:25]],
        status=status,
        reasons=reasons,
    )


def reconcile_universe(
    data_a: dict[str, DailyBars], data_b: dict[str, DailyBars], cfg: ValidationConfig
) -> ReconciliationReport:
    symbols = sorted(set(data_a) & set(data_b))
    missing = sorted(set(data_a) ^ set(data_b))
    rows = [reconcile_symbol(data_a[s], data_b[s], cfg) for s in symbols]
    any_a = next(iter(data_a.values()))
    any_b = next(iter(data_b.values()))
    report = ReconciliationReport(
        provider_a=any_a.meta.provider,
        provider_b=any_b.meta.provider,
        tolerance_daily=cfg.recon_daily_tol,
        max_breach_frac=cfg.recon_max_breach_frac,
        hard_cap=cfg.recon_hard_cap,
        symbols=rows,
    )
    if missing:
        # A symbol present on one side only is itself a material discrepancy.
        rows.append(
            SymbolReconciliation(
                symbol=",".join(missing),
                provider_a=report.provider_a,
                provider_b=report.provider_b,
                n_days_a=0,
                n_days_b=0,
                n_common=0,
                dates_only_in_a=0,
                dates_only_in_b=0,
                mean_abs_diff=float("nan"),
                max_abs_diff=float("nan"),
                max_abs_diff_date=None,
                n_breaches=0,
                breach_frac=float("nan"),
                breach_dates=[],
                status="fail",
                reasons=["symbol(s) present in only one provider's snapshot"],
            )
        )
    return report


def write_reports(report: ReconciliationReport, out_dir: Path, stem: str) -> tuple[Path, Path]:
    """Write machine-readable JSON and a concise human-readable text report."""
    out_dir.mkdir(parents=True, exist_ok=True)
    jpath = out_dir / f"{stem}.json"
    payload: dict[str, Any] = asdict(report)
    payload["status"] = report.status
    jpath.write_text(json.dumps(payload, indent=2, sort_keys=True))

    lines = [
        f"Cross-provider reconciliation: {report.provider_a} vs {report.provider_b}",
        f"Overall status: {report.status.upper()}",
        f"Daily tolerance {report.tolerance_daily:.4f}; allowed breach fraction "
        f"{report.max_breach_frac:.2%}; hard cap {report.hard_cap:.4f}",
        "",
        f"{'symbol':8} {'common':>7} {'mean|d|':>10} {'max|d|':>10} {'breach':>7}  status",
    ]
    for s in report.symbols:
        lines.append(
            f"{s.symbol:8} {s.n_common:>7} {s.mean_abs_diff:>10.2e} "
            f"{s.max_abs_diff:>10.2e} {s.n_breaches:>7}  {s.status}"
        )
        for r in s.reasons:
            lines.append(f"    - {r}")
    tpath = out_dir / f"{stem}.txt"
    tpath.write_text("\n".join(lines) + "\n")
    return jpath, tpath
