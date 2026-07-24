# Staged Implementation Plan

Each phase ends with: tests green, `PROJECT_STATE.md` updated, work committed.
No phase begins until the previous phase's exit gate is met. Parameter research
(Phase 4) is blocked until the data layer and engine pass their test gates.

## Phase 0 — Charter & planning *(this phase)*
Deliverables: `RESEARCH_CHARTER.md`, architecture, this plan, decision log,
risk register, experiment-registry schema.
**Exit gate:** owner has reviewed the unresolved decisions in `DECISIONS.md`
(defaults apply if no objection).

## Phase 1 — Scaffold + data layer
- `pyproject.toml` (uv, Python 3.12), src layout, ruff + mypy + pytest wiring, CI-friendly `make`/CLI entry points.
- Pydantic config models; YAML configs; structured logging; seed management.
- Data acquisition (primary provider + secondary cross-check), immutable parquet
  snapshot cache with content hashes and a snapshot manifest.
- Data validation: calendar alignment vs. NYSE sessions, missing-day detection,
  split/dividend consistency (adjusted vs. raw reconciliation), outlier and
  stale-price flags, per-asset inception handling.
- Unit tests: cache determinism, adjustment correctness on known split/dividend
  events, validation failure modes (fail-closed).
**Exit gate:** two independent sources agree on total returns within tolerance
for all 11 tickers; all Phase 1 tests pass; snapshot hash recorded.

## Phase 2 — Backtest engine + synthetic verification
- Lagged vectorized engine with explicit t/t+1 semantics; next-open,
  close-to-close, and delayed execution conventions; whole-share mode;
  dividend/cash accounting; cost model.
- Synthetic-data test suite where answers are computed by hand: flat prices
  (P&L = −costs), deterministic linear trends, a single known dividend, a known
  split, a one-asset always-in strategy replicating buy-and-hold exactly,
  a deliberately leaky signal that the leakage guard must catch.
- Property tests: accounting identity (NAV change = price P&L + dividends −
  costs) holds on random data; no NaN propagation.
**Exit gate:** all synthetic cases match hand calculations to numerical
tolerance; leakage tripwire demonstrably fires.

## Phase 3 — Signals, portfolio construction, risk layer
- Trend filter, time-series momentum, cross-sectional rank, vol-scaled sizing,
  portfolio vol targeting (scale-down only), correlation-aware caps, defensive
  BIL allocation, optional drawdown control behind a config flag (default off).
- Unit tests for lag-safety of every feature; benchmark + naive baseline
  implementations.
**Exit gate:** baselines reproduce known published-order-of-magnitude behavior
on development data (sanity, not fitting); signal tests pass.

## Phase 4 — Development-sample research (inception→2016)
- Pre-register hypotheses per experiment in `EXPERIMENTS.csv`; coarse grids only.
- Sensitivity surfaces, ablations (drop-one-asset, drop-one-rule), subperiod and
  regime slices, turnover and cost accounting, block bootstrap.
**Exit gate:** a candidate family satisfying the stability rules of the charter
(§7), or a documented finding that none does.

## Phase 5 — Validation (2017–2021) + walk-forward
- Anchored expanding-window walk-forward across development+validation;
  cost/delay/missing-data stress tests; deflated Sharpe with registry trial
  count; acceptance criteria A1–A8 evaluated.
**Exit gate:** pass → freeze configuration (tag + config hash). Fail → back to
Phase 4 with the failure documented; validation may be consulted only a small,
counted number of times.

## Phase 6 — Untouched out-of-sample (2022→present), run once
- Single run of the frozen configuration; criteria A9. Results reported as-is.
**Exit gate:** report written. Any post-hoc change reclassifies the period per
charter §6.

## Phase 7 — Paper trading + operations
- Broker paper integration, order diffing with duplicate prevention, position
  reconciliation, market-hours and price-sanity checks, kill switch, audit log,
  daily monitoring job, tracking-error report vs. simulation.
**Exit gate:** N weeks (decision D8) of paper trading with simulation tracking
error within tolerance and zero safety-gate violations. Live trading is out of
scope until explicitly authorized.
