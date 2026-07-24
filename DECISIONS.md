# Decision Log

Format: `D<n> | date | status (OPEN/DEFAULTED/DECIDED) | decision | rationale/consequence`.

## Decided (owner amendments of 2026-07-24 incorporated)

### D1 — 2026-07-24 — DECIDED — Data sources (as amended)
Provider-neutral interface (`providers/base.py`) with two research adapters:
Yahoo (direct chart-API client over `requests`) and Stooq (CSV endpoint).
Roles are differentiated by *capability*, pending empirical confirmation:
- Yahoo supplies raw OHLCV + separate adjusted close + dividend/split records
  (`adjustment_mode="raw_plus_adjusted"`) → **candidate** canonical research
  source, because institutional accounting requires raw prices and explicit
  distributions, which Stooq's endpoint structurally cannot supply.
- Stooq supplies split+dividend pre-adjusted OHLCV only
  (`fully_adjusted_only`) → independent total-return / price-movement
  cross-check.
- Neither is assumed correct; cross-provider reconciliation compares
  independently constructed total-return series, fails validation on material
  discrepancy, and writes machine- and human-readable reconciliation reports.
- Either adapter is replaceable without touching research/signal/portfolio/
  backtest layers (they consume only `DailyBars`).
- No silent repair: validation reports vendor problems, never patches them.
- The **empirical internal-consistency inspection is still outstanding**: both
  vendors are currently unreachable from this execution environment
  (Yahoo: persistent HTTP 429 rate-limiting of this egress IP; Stooq: serves a
  JavaScript browser-verification challenge instead of CSV). Recorded as
  Phase 1 blocker B1 in PROJECT_STATE.md. Canonical-source selection remains
  provisional until reconciliation runs on real data.
- Implementation note: the yfinance library (1.5.2) hard-depends on curl_cffi
  browser-TLS impersonation, which this environment's egress proxy terminates;
  the direct chart-API adapter avoids that dependency and is smaller to audit.
- Source limitations, licensing, adjustment methodology, timezone conventions,
  and reproducibility risks documented in docs/DATA_SOURCES.md.

### D2 — 2026-07-24 — DECIDED — Backtest engine (as amended)
Small in-house engine, deliberately narrow: daily bars, long-only, cash,
next-session execution, whole-share mode. No intraday, shorting, derivatives,
margin, tax lots, or advanced order types, and no speculative abstractions for
them. Scope expands only if a frozen charter revision requires it.

### D3 — 2026-07-24 — DECIDED — Execution conventions (as amended)
Primary: next-session open. Additionally implemented (Phase 2) as execution
STRESS SCENARIOS ONLY, never model-selection targets: next-session close,
two-session-delayed open, and a next-session VWAP proxy **only if** defensible
data exists (daily OHLCV supports only crude VWAP proxies; if it cannot be
defended it will be omitted with a note, not approximated silently).
Overnight gaps are modeled explicitly (signal at close t, fill at open t+1).

### D4 — 2026-07-24 — DECIDED — Rebalancing (as amended)
Minimum viable strategy uses PURE monthly rebalancing. Weekly risk checks and
no-trade bands are excluded from the MVS; the engine/config may support them
later but they default to disabled and each requires its own registered
experiment (they alter turnover, path dependence, and drawdown behavior).

### D5 — 2026-07-24 — DECIDED — Volatility targeting (as amended)
Engine supports portfolio vol targeting but it is NOT presumed beneficial.
Phase 4 must compare, as pre-registered experiments: (1) unscaled allocation,
(2) asset-level inverse-vol sizing, (3) portfolio-level scale-down-only
targeting with 10% annualized as the pre-registered candidate level. Selection
by robustness region and pre-stated criteria, never by best historical Sharpe.
No leverage anywhere.

### D6/D7 — 2026-07-24 — DECIDED — History & sample boundaries (as amended)
2022-01-01 untouched-OOS boundary retained and enforced in code (gate.py:
fetch clamping + load truncation; dual authorization required: config flag
with written reason AND environment token; tested).
Development start and validation architecture are NOT frozen until the
verified availability table exists (`quantfolio availability` produces it:
first reliable raw price, first adjusted price, first dividend, first volume,
vendor gaps, declared inception, simulation-eligibility date per instrument).
No pre-inception histories are synthesized; no index/mutual-fund/other-ETF
returns under the same ticker identity. Any cash/T-bill proxy pre-BIL must be
a distinct, separately named instrument with documented construction — not yet
implemented; will be registered before use. Universe membership at every
simulated date includes only genuinely available instruments (`eligibility.py`,
tested). If verified availability undermines a 2004 start, a revised rule-based
start will be recommended without accessing any post-2021 strategy results.

### D8 — 2026-07-24 — DECIDED — Broker (as amended)
Alpaca is the first *proposed* paper-broker adapter only, behind the broker
interface; not an architectural assumption. No broker integration in Phase 1
(none implemented).

### D9 — 2026-07-24 — DECIDED — Selection breadth (as amended)
No frozen top-N. The first strategy uses absolute trend qualification with
transparent risk allocation across ALL qualifying assets. Top-N selection is a
later incremental hypothesis with N-dependence treated as robustness.

### D10 — 2026-07-24 — DECIDED — Drawdown overlay (as amended)
OFF by default; not implemented in Phase 1 beyond the reserved risk-control
interface location (portfolio/risk.py in the architecture).

### D11 — 2026-07-24 — DECIDED — Python/tooling
Python 3.12 via uv (`uv.lock` pinned); ruff lint+format; mypy strict on src/;
pytest (+ coverage); structlog; GitHub Actions CI on push and PR (install from
lockfile, format check, lint, type check, unit tests + coverage, import smoke
test). Actions pinned to stable major versions (checkout@v4, setup-uv@v6,
upload-artifact@v4).

### D12 — 2026-07-24 — DECIDED — Sample partition
dev → 2016-12-31 / validation 2017-01-01→2021-12-31 / untouched OOS
2022-01-01→present. Recorded before any data download. (Development/validation
internal boundaries remain revisable per D6/D7 until the availability table is
verified; the OOS boundary is not.)

### D13 — 2026-07-24 — DECIDED — Accounting methodology (owner requirement)
Institutional-style accounting is the standard: raw tradable prices drive
executions, market values, and share quantities; splits alter share counts
without economic value change; cash dividends post to cash on their
economically appropriate dates; total returns emerge from price changes plus
distributions. Adjusted prices are usable for signal construction only after
the leakage proof (Phase 2/3); adjusted-price returns are NEVER combined with
separately credited dividends (enforced in `total_return_series`, tested).
Stooq data, having no raw prices, is confined to cross-check duty. If canonical
raw+distribution data proves unreliable, any adjusted-price research mode will
be isolated, labeled a research approximation, and barred from execution-
accounting claims. Tests exist for dividend double-counting, mishandled
splits, and raw/adjusted inconsistency (`check_adjustment_consistency` suite).

### D14 — 2026-07-24 — DECIDED — Benchmark definitions (owner requirement)
Defined exactly, before implementation:
1. **Cash:** BIL total return from its availability date; before that, the
   registered cash-proxy instrument (D6/D7) once created — never spliced under
   BIL's identity.
2. **SPY buy-and-hold:** total return from SPY's eligibility date.
3. **Equal-weight risk basket:** all historically eligible risk assets
   (defensive/cash excluded), equal weights, monthly rebalanced, same
   execution convention and cost model as the strategy.
4. **60/40:** 60% SPY / 40% IEF, monthly rebalanced, no leverage, same
   execution convention and cost model, active only from the date both
   instruments are eligible (IEF: 2002-07 per declared inception, to verify).
No undocumented predecessor returns spliced into any benchmark.
