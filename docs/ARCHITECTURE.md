# Repository Architecture

Status: proposed (Phase 0). Directories are created as their phase begins.

```
my-project/
├── pyproject.toml              # uv-managed; Python 3.12; pinned deps via uv.lock
├── uv.lock
├── README.md
├── RESEARCH_CHARTER.md         # objective, hypotheses, protocol, criteria (append-only spirit)
├── PROJECT_STATE.md            # updated at end of every major phase
├── DECISIONS.md                # numbered, dated decision log
├── EXPERIMENTS.csv             # experiment registry (schema in header; append-only)
├── RISKS.md                    # failure-mode register
├── config/
│   ├── strategy.yaml           # universe, lookbacks, caps, vol target (pydantic-validated)
│   ├── costs.yaml              # spread tiers, slippage, fees
│   ├── backtest.yaml           # sample splits, execution convention, seeds
│   └── execution.yaml          # broker/paper settings; secrets via env vars only
├── src/quantfolio/             # single installable package
│   ├── config.py               # pydantic models; single source of truth for all knobs
│   ├── data/
│   │   ├── acquire.py          # provider adapters (primary + cross-check source)
│   │   ├── cache.py            # parquet snapshot store, content-hashed, immutable
│   │   └── validate.py         # calendar gaps, splits/dividends, outliers, staleness
│   ├── signals/
│   │   ├── features.py         # returns, vol estimates, trend measures (all lag-safe)
│   │   └── rules.py            # trend filter, ts-momentum, cross-sectional rank
│   ├── portfolio/
│   │   ├── construct.py        # target weights: vol scaling, caps, defensive BIL logic
│   │   └── risk.py             # portfolio vol targeting, correlation-aware constraints
│   ├── backtest/
│   │   ├── engine.py           # lagged vectorized engine w/ explicit event semantics
│   │   ├── costs.py            # spread/slippage/fee model
│   │   └── accounting.py       # positions, cash, dividends, whole-share mode
│   ├── analysis/
│   │   ├── metrics.py          # CAGR, Sharpe, Sortino, DD, VaR/ES, DSR, etc.
│   │   ├── attribution.py      # by-asset and by-signal contribution
│   │   ├── robustness.py       # sensitivity grids, bootstrap, stress harness
│   │   └── walkforward.py      # anchored expanding-window evaluation
│   ├── execution/
│   │   ├── orders.py           # target→order diffing, whole shares, duplicate guard
│   │   ├── broker.py           # broker interface; paper implementation first
│   │   └── safety.py           # kill switch, sanity checks, fail-closed gates
│   ├── monitor/
│   │   └── audit.py            # structured JSON audit log of every decision/order
│   └── cli.py                  # `quantfolio` CLI: fetch/validate/backtest/report/paper
├── tests/
│   ├── unit/                   # per-module; incl. leakage, lagging, costs, accounting
│   ├── synthetic/              # hand-computable scenarios with exact expected answers
│   └── integration/            # end-to-end on frozen fixture data
├── notebooks/                  # exploratory only; nothing load-bearing lives here
├── data/                       # gitignored parquet cache + snapshot manifest
└── docs/
    ├── ARCHITECTURE.md         # this file
    └── IMPLEMENTATION_PLAN.md  # staged plan
```

## Design rules

1. **One code path.** Research backtests, walk-forward, and paper trading all
   call the same `signals/` and `portfolio/` functions. The backtest engine and
   the live order generator consume identical target-weight frames.
2. **Explicit time semantics.** Every DataFrame carries a documented convention:
   a signal row indexed `t` uses data through close of `t` and may influence
   trades no earlier than `t+1`. The engine enforces this with an assertion
   layer, not a comment.
3. **Immutable data snapshots.** Every backtest references a snapshot ID
   (content hash of the parquet inputs). Re-running with a fresh download is a
   *new* snapshot and is diffed against the old one before use.
4. **Fail closed.** Data validation failures, stale quotes, unreconciled
   positions, or config-hash mismatches abort order generation with a logged
   reason. No order is ever emitted on a "probably fine".
5. **Config over code.** Universe, lookbacks, caps, cost assumptions, and sample
   splits live in validated YAML; the config hash is stamped into every result
   and every `EXPERIMENTS.csv` row.
6. **Library policy.** pandas + numpy + scipy + statsmodels for math; pydantic
   for config; typer/argparse for CLI; structlog for logging; pytest (+
   hypothesis for property tests) for testing; matplotlib for reports. No
   monolithic backtesting framework — the engine is small enough to audit and is
   verified against hand-computed synthetic cases instead.
