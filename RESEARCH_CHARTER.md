# Research Charter — Multi-Asset Trend & Tactical Allocation (Phase 0)

Status: **DRAFT v1.0** — written before any data has been downloaded or any backtest run.
Date: 2026-07-24
Owner: Quantitative research (this engagement)

---

## 1. Objective

Design, validate, and paper-trade a **medium-frequency, long-only, multi-asset
trend-following and tactical-allocation strategy** on daily data for highly liquid
US-listed ETFs. The goal is *not* to maximize a historical backtest. The goal is to
identify a **simple, economically defensible rule set** with a reasonable chance of
surviving unseen regimes, realistic costs, implementation friction, and modest
parameter perturbation.

A strategy that is mediocre but honest beats a strategy that is spectacular and
overfit. Every process rule in this charter exists to enforce that preference.

## 2. Universe

Configurable; initial set (defensive asset in bold):

| Ticker | Sleeve | Approx. inception (to verify in Phase 1) |
|--------|--------------------------|------|
| SPY | US large-cap equity | 1993 |
| QQQ | US large-cap growth/tech | 1999 |
| IWM | US small-cap equity | 2000 |
| EFA | Developed intl equity | 2001 |
| EEM | Emerging-mkt equity | 2003 |
| TLT | Long US Treasuries | 2002 |
| IEF | Intermediate Treasuries | 2002 |
| GLD | Gold | 2004 |
| DBC | Broad commodities | 2006 |
| VNQ | US REITs | 2004 |
| **BIL** | **1–3 mo T-bills (cash proxy)** | 2007 |

Assets enter the tradable universe only once they have sufficient history for the
longest lookback in use (dynamic availability — no survivorship shortcut, no
backfilled proxies inside the tradable set). Before BIL's inception the *cash
return* (not a tradable position) is proxied by a 13-week T-bill yield series;
this proxy is used for accounting only and is flagged in every report that spans it.

## 3. Formal strategy hypothesis (stated before testing)

**H1 (time-series momentum / trend):** Asset classes exhibit medium-horizon
(≈3–12 month) return continuation, driven by slow-moving capital, investor
under-reaction, and pro-cyclical flows. An asset trading above its own trailing
trend measure has a higher conditional risk-adjusted expected return than one
trading below it; the below-trend state is disproportionately associated with the
left tail.

**H2 (cross-sectional selection):** Among assets passing an absolute trend filter,
relative medium-horizon strength contains modest additional information for
ranking, but its main practical value is *portfolio concentration control*, not
alpha.

**H3 (volatility scaling):** Scaling positions inversely to trailing volatility and
capping portfolio-level expected volatility improves risk-adjusted returns mainly
by **truncating exposure in crises** (volatility clusters; the vol–return relation
is asymmetric), not by raising average returns.

**Economic rationale summary:** the strategy harvests the well-documented
trend/absolute-momentum premium across asset classes and otherwise defends
capital in cash. It is expected to **underperform buy-and-hold in strong
uninterrupted bull markets** (whipsaw + lag cost) and to earn its keep in
prolonged drawdowns. If the backtest does not show this signature trade-off, that
is evidence of a bug or overfitting, not of brilliance.

**Falsifiable predictions (testable, pre-registered):**
1. The trend filter reduces maximum drawdown vs. an always-invested equal-weight
   portfolio of the same assets, at the cost of some CAGR in bull subperiods.
2. Performance is broadly insensitive to lookback choice inside 6–12 months;
   if only one narrow lookback works, H1 is rejected for this universe.
3. The defensive (BIL) allocation is occupied materially during 2008-type and
   2022-type regimes in development data.
4. After-cost results survive a doubling of assumed transaction costs.

## 4. Benchmarks and baselines (fixed before research)

- **Market benchmark:** SPY total return.
- **Static diversified benchmark:** 60/40 (SPY/IEF), monthly rebalanced.
- **Naive baseline strategy:** equal-weight the 10 risk assets, monthly
  rebalanced, no signals — isolates the value of *diversification alone*.
- The strategy must be judged against all three; beating SPY is not required
  (long-only defensive strategies rarely do in bull-heavy samples), but beating
  the naive baseline on risk-adjusted, after-cost terms in validation **is**.

## 5. Data & execution assumptions

- Daily OHLCV, dividends, and splits; total-return (adjusted) series for signals
  and P&L, unadjusted prices for share counts and cost modelling.
- Signals computed strictly from data available at that day's close ("decide
  after close"); orders execute at the **next session's open** (base case).
  Close-to-close and T+1-close execution are reported as stress variants.
- Long-only, no leverage, max aggregate exposure 100%, max single position 25%
  (configurable), cash permitted, fractional shares in simulation with a
  whole-share execution mode.
- Costs (base case, to be stress-tested at 2x and 4x): commission $0,
  half-spread ≈ 1–2.5 bp per side by asset liquidity tier, slippage 1 bp,
  optional management-fee drag parameter. These ETFs are among the most liquid
  instruments in the world; costs are small but **never zero**.
- Deterministic: pinned dependencies, seeded RNG, content-hashed data snapshots.

## 6. Sample partition (locked now, before any download)

| Segment | Period | Use |
|---|---|---|
| Development (in-sample) | inception → 2016-12-31 | hypothesis testing, parameter regions |
| Validation | 2017-01-01 → 2021-12-31 | walk-forward confirmation; consult sparingly |
| **Untouched out-of-sample** | **2022-01-01 → present** | **run exactly once, on the frozen final configuration** |

Rules:
- The OOS segment is never plotted, summarized, or peeked at during development.
- Any design change made after viewing an OOS result reclassifies that period as
  development data and requires a **new** untouched period (subsequent live/paper
  time) before any robustness claim.
- Walk-forward (anchored expanding window, annual refit boundaries) runs inside
  development + validation only.

## 7. Anti-overfitting protocol

1. **Hypotheses first.** Every experiment gets a row in `EXPERIMENTS.csv` with a
   written hypothesis *before* the run; rejected experiments stay in the registry.
2. **Coarse grids, region not point.** Parameters are examined on coarse grids
   (e.g., lookback ∈ {63, 126, 189, 252}d). A configuration is acceptable only if
   its **neighborhood** performs comparably: median Sharpe of ±1 grid-step
   neighbors ≥ 80% of the candidate's. Narrow peaks are rejected outright.
3. **Trial counting.** The registry records the cumulative number of strategy
   variants examined; final reporting includes a Deflated Sharpe Ratio using that
   count. We do not get to forget our discarded trials.
4. **No metric shopping.** Primary decision metric fixed now: after-cost Sharpe
   subject to max-drawdown and turnover constraints (§8). Other metrics are
   reported, never used to rescue a failed candidate.
5. **Parsimony budget.** The production rule set may use at most: one trend
   filter, one momentum ranking, one vol-scaling scheme, one portfolio vol
   target, one defensive rule. Any added mechanism (e.g., drawdown control) must
   pay for itself in validation *and* survive the sensitivity tests, else it is
   dropped even if it "helps" in-sample.
6. **Stress before praise.** Cost doubling, one-day execution delay, missing-data
   injection, and block-bootstrap resampling run on every candidate before it is
   discussed as "promising".
7. **Reproducibility gate.** A result that cannot be regenerated bit-identically
   from config + data snapshot + commit hash does not exist.

## 8. Acceptance / rejection criteria (initial; may be tightened, never loosened)

**Acceptance — all of the following on validation (2017–2021, after costs):**
- A1. Sharpe ≥ naive equal-weight baseline's Sharpe, and Sharpe ≥ 0.5 absolute.
- A2. Max drawdown ≤ 25% and ≤ 60% of the naive baseline's max drawdown.
- A3. Parameter-region stability per §7.2 (no narrow peaks).
- A4. Survives 2x cost stress with Sharpe degradation < 0.15.
- A5. Survives +1-day execution delay with Sharpe degradation < 0.25.
- A6. Annual one-way turnover ≤ 500% (target well below; capacity is not a
  concern at this AUM but turnover proxies for fragility).
- A7. Deflated Sharpe Ratio > 0 given the registry's trial count.
- A8. Behavior matches the pre-registered economic signature (§3 predictions
  1–3) — a strategy that wins for reasons it shouldn't is rejected.

**Then, on the single untouched OOS run (2022→present):**
- A9. OOS after-cost total return > BIL (i.e., beat cash) and OOS max drawdown
  ≤ 1.5× the validation-era max drawdown. OOS Sharpe may be low — the bar is
  "no evidence of breakage," not "confirmation of alpha" over ~4.5 years.

**Automatic rejection triggers:**
- R1. Any look-ahead/leakage found → all results from affected code void.
- R2. Best parameter's neighbors fail §7.2 → reject the family member, not
  just re-tune.
- R3. Result driven by a single asset or a single 6-month window (ablation and
  subperiod checks) → reject.
- R4. After-cost edge disappears under 2x costs → reject.
- R5. Any manual, undocumented data edit → results void.

## 9. Claims discipline

Vocabulary is restricted: results are labeled **research**, **validation**,
**untouched OOS**, **paper**, or **live**, and no claim of "robust",
"deployable", or "profitable" may be made from a lower tier about a higher one.
Nothing in this project is "production-ready" until paper trading has run without
material tracking error against simulation for a pre-agreed period.
