# quantfolio — systematic multi-asset trend & tactical allocation

A reproducible research and (eventually) paper-trading platform for a
medium-frequency, long-only, multi-asset trend-following strategy on liquid
US-listed ETFs. The project optimizes for **honesty and survivability**, not
backtest Sharpe: pre-registered hypotheses, an append-only experiment registry,
locked out-of-sample data, and a fail-closed execution path.

**Current status: Phase 0 complete (charter & planning). No code, no data, no
results yet.** See `PROJECT_STATE.md` for the live status.

## Project documents

| File | Purpose |
|------|---------|
| `RESEARCH_CHARTER.md` | Objective, hypotheses, sample partition, anti-overfitting protocol, acceptance/rejection criteria |
| `docs/ARCHITECTURE.md` | Repository & module architecture, design rules |
| `docs/IMPLEMENTATION_PLAN.md` | Phases 0–7 with exit gates |
| `DECISIONS.md` | Numbered decision log (open defaults + decided) |
| `RISKS.md` | Failure-mode register with planned controls |
| `EXPERIMENTS.csv` | Append-only experiment registry (schema row included) |
| `PROJECT_STATE.md` | Updated at the end of every major phase |

## Ground rules (abbreviated — the charter is authoritative)

- Signals use only information available at their timestamp; execution is next
  session's open; no same-bar fills.
- 2022-01-01 → present is **untouched out-of-sample** and is run exactly once
  on the frozen final configuration.
- Every result is reproducible from `(config hash, code commit, data snapshot)`.
- Rejected experiments are recorded, never deleted; Sharpe ratios are deflated
  by the registry's cumulative trial count.
- The system fails closed: bad or stale data prevents orders rather than
  generating them. Live trading requires explicit owner approval and is out of
  scope for now.

## Planned tooling (Phase 1)

Python 3.12 via [uv](https://docs.astral.sh/uv/), pandas/numpy/scipy/statsmodels,
pydantic-validated YAML config, structlog, pytest (+ hypothesis), ruff, mypy.
