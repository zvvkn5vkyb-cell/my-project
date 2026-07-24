# Decision Log

Format: `D<n> | date | status (OPEN/DEFAULTED/DECIDED) | decision | rationale/consequence`.
Defaults apply automatically if the owner does not object; "DEFAULTED" is
upgraded to "DECIDED" on explicit confirmation.

## Unresolved decisions with recommended defaults

### D1 — Market data source
**Recommended default:** Stooq as primary daily OHLCV source with **yfinance
(Yahoo)** as the mandatory secondary cross-check; both cached to immutable
snapshots. Add a paid, contractual source (Tiingo/Norgate/EODHD) before any live
capital.
**Consequence:** zero cost and quick start, but both free sources are
non-contractual and can silently revise adjusted prices. Mitigated by dual-source
reconciliation with tolerance alarms and content-hashed snapshots; residual risk
of shared upstream errors remains and is accepted for research/paper phases only.

### D2 — Backtest engine: build vs. framework
**Recommended default:** build a small in-house lagged-vectorized engine
verified against hand-computed synthetic cases; no vectorbt/zipline/bt.
**Consequence:** more of our own test burden, but full auditability of time
semantics, costs, and accounting — the exact places where frameworks hide
assumptions. Engine scope stays small because the strategy is daily-frequency
and long-only.

### D3 — Execution convention (base case)
**Recommended default:** decide after close at `t`, execute at open of `t+1`
(MOO-style), with close-to-close and `t+2` delay reported as stress variants.
**Consequence:** conservative and implementable by a retail-grade broker;
overnight gap risk between signal and fill is real and is *included* in results
rather than assumed away.

### D4 — Rebalance frequency and no-trade bands
**Recommended default:** monthly scheduled rebalance (last trading day signal,
first-open execution) plus a weekly *risk-only* check that can move holdings to
BIL; no-trade band of ±20% relative deviation per position before an order is
generated.
**Consequence:** turnover and costs stay low and signals stay statistically
honest (fewer effective trials than daily trading), at the cost of up to a week
of lag in de-risking between scheduled dates.

### D5 — Volatility target level and mechanism
**Recommended default:** 10% annualized portfolio vol target, **scale-down
only** (no leverage to scale up), estimator = trailing EWMA (~60d effective) on
daily returns with a shrinkage floor; excess goes to BIL.
**Consequence:** realized vol will sit *below* 10% in calm regimes (a return
drag vs. targeting exactly), which is the price of the no-leverage constraint.
10%/25%-cap keeps single-asset risk bounded; the level itself will be tested for
region-stability, not optimized.

### D6 — Sample start and dynamic universe entry
**Recommended default:** backtest starts 2004-12 (post-GLD inception); DBC and
BIL enter dynamically at inception + required lookback; cash return before BIL
uses a 13-week T-bill proxy for accounting only. A 2007-06→present "full
universe" subperiod is always reported alongside.
**Consequence:** captures the 2008 crisis with a nearly full universe (the
single most informative regime for this strategy class) at the cost of a small
early window with 9–10 assets and mild pre-2007 cash-proxy dependence.

### D7 — Untouched OOS boundary
**Recommended default:** lock 2022-01-01 → present as the untouched test
period, per charter §6.
**Consequence:** development loses the 2022 bond-equity joint drawdown — the
harshest known test for a strategy that treats Treasuries as a defensive asset.
That is deliberate: it is exactly the kind of regime the strategy must handle
*unseen*. The cost is a development sample whose defensive assets look better
than the future may be.

### D8 — Paper-trading broker and duration
**Recommended default:** Alpaca paper-trading API (free, REST, supports
whole-share and fractional); minimum **8 weeks** of paper trading with
simulation tracking error < 0.1% NAV/week before any live discussion.
**Consequence:** requires free API keys from the owner at Phase 7; Alpaca is
US-equities/ETF-only, which matches the universe. Broker abstraction layer keeps
switching cost low.

### D9 — Cross-sectional selection breadth (top-N)
**Recommended default:** hold up to top 6 of the assets passing the absolute
trend filter (fewer if fewer qualify; remainder to BIL). N is a robustness
dimension, not an optimized parameter: 4–8 must all be viable.
**Consequence:** N=6 with a 25% cap yields sensible weights without forced
concentration; if results depend materially on N inside 4–8, charter §8 R2
rejects the family.

### D10 — Drawdown-control overlay
**Recommended default:** OFF in the base configuration. Implemented behind a
config flag and evaluated skeptically in Phase 4 as a *separate registered
experiment*.
**Consequence:** avoids stacking a second, correlated de-risking mechanism on
top of trend + vol targeting (redundant in most samples, and a classic source of
in-sample flattery). If it can't prove marginal value in validation, it stays off.

## Decided

### D11 — 2026-07-24 — DECIDED — Python/tooling
Python 3.12 via uv; `uv.lock` pinned; ruff (lint+format), mypy strict on
`src/`, pytest. Rationale: reproducibility and speed; container currently ships
3.11 so uv provisions the interpreter.

### D12 — 2026-07-24 — DECIDED — Sample partition
As charter §6 (dev → 2016 / validation 2017–2021 / OOS 2022→). Recorded before
any data download.
