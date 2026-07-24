# Risk & Failure-Mode Register

Severity: C=critical (invalidates results or loses money), H=high, M=medium.
Status: OPEN until a control is implemented *and tested*.

## Methodological (can silently invalidate research)

| ID | Sev | Failure mode | Planned control | Status |
|----|-----|--------------|-----------------|--------|
| M1 | C | Look-ahead / same-bar execution (signal at close t fills at close t) | Engine-enforced t/t+1 assertion layer; leakage tripwire test with a deliberately leaky signal | OPEN |
| M2 | C | Future leakage via adjusted prices (today's dividend adjustment rewrites history used "as of" the past) | Signals from adjusted series are recomputed per snapshot; point-in-time caveat documented; cross-source reconciliation | OPEN |
| M3 | C | Overfitting via multiple testing / metric shopping | Charter §7: registry trial counting, DSR, fixed decision metric, coarse grids, region-not-point rule | OPEN |
| M4 | C | Silent contamination of the untouched OOS period | OOS dates excluded at the data-loader level behind a config gate; single-run policy in charter §6 | OPEN |
| M5 | H | Survivorship bias from universe choice (all 11 ETFs survived) | Acknowledged, not fully fixable: universe chosen by 2026 hindsight. Mitigants: asset-class (not stock) level, dynamic inception entry, ablation tests; limitation stated in all reports | OPEN |
| M6 | H | Cost model too optimistic | 2x/4x cost stress required for acceptance (A4) | OPEN |
| M7 | H | Backtest engine bug producing plausible-looking numbers | Synthetic hand-computed test suite; buy-and-hold replication identity; accounting property tests | OPEN |
| M8 | M | Regime dependence mistaken for skill (bond bull 2004–2021 flatters TLT/IEF defense) | Subperiod + regime slicing; rising-rate stress noted; OOS period (2022→) is the counter-regime | OPEN |
| M9 | M | Free data sources revise or break | Dual-source reconciliation, immutable snapshots, tolerance alarms (D1) | CONTROL BUILT (reconcile harness tested on fixtures; live run pending B1) |
| M10 | H | Execution environment egress IP blocked by free vendors (Yahoo 429, Stooq JS challenge) — live reconciliation impossible from this container | Retry scheduling; escalate to owner with keyed-provider or owner-network-fetch options; never circumvent anti-bot controls | OPEN (B1 in PROJECT_STATE.md) |

## Operational (paper/live phases)

| ID | Sev | Failure mode | Planned control | Status |
|----|-----|--------------|-----------------|--------|
| O1 | C | Orders generated from stale/corrupt data | Fail-closed validation gate before order generation; max-age staleness check | OPEN |
| O2 | C | Duplicate order submission (retry/crash loop) | Idempotency keys per rebalance ID; order-state reconciliation before submit | OPEN |
| O3 | C | Position drift between broker and internal book | Pre-trade reconciliation; abort on mismatch | OPEN |
| O4 | H | Runaway behavior with no human brake | Kill switch (file/flag + CLI), manual-override mode, paper-default config | OPEN |
| O5 | H | Fat-finger config (e.g., vol target 100 vs 0.10) | Pydantic bounds validation; config-hash stamped and diffed against last run | OPEN |
| O6 | M | Trading through halts/holidays/short sessions | Exchange-calendar market-hours check before submission | OPEN |
| O7 | M | Broker API outage mid-rebalance | Resumable order plan; partial-fill reconciliation; alert, never blind-retry | OPEN |
| O8 | M | Secrets leakage into repo/logs | Env-var-only secrets, no secrets in YAML, log scrubber, gitignore audit | OPEN |

## Strategy-economic (known, accepted, must be monitored)

- **E1:** Trend following whipsaws in sideways/V-shaped markets (2015-16-, 2020-style
  reversals). Expected cost of the strategy class; monitored, not "fixed" by
  added complexity.
- **E2:** Long-only constraint means the defensive edge depends on cash/bond
  behavior in equity drawdowns; in joint bond-equity selloffs (2022) BIL is the
  only true defense.
- **E3:** Crowding: multi-asset trend is a widely known premium; expected Sharpe
  should be assumed materially below long-run backtest values.
- **E4:** Single-strategy concentration — this platform initially has no
  diversification across strategy families. A mediocre year is a mediocre year.
