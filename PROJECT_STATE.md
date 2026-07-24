# PROJECT_STATE

Last updated: 2026-07-24 — end of **Phase 1 (data infrastructure)** — code
complete and green; one live-data blocker outstanding (B1, below).

## Project history

- **Phase 0** (2026-07-24): charter, hypotheses, architecture, staged plan,
  decision/risk registers, experiment-registry schema. PR #1.
- **Phase 1** (2026-07-24): owner amendments to D1–D10 incorporated
  (DECISIONS.md rewritten; D13 accounting methodology and D14 benchmark
  definitions added). Research data infrastructure implemented per below.

## Work completed (Phase 1)

- **Environment:** Python 3.12.11 via uv, `uv.lock` pinned; ruff (lint+format,
  clean); mypy strict on `src/` (clean); pytest + coverage; structlog;
  GitHub Actions CI (`.github/workflows/ci.yml`) running format/lint/type/
  tests/coverage/import-smoke on push and PR, actions pinned to stable majors.
- **Config** (`config.py`, `config/data.yaml`): pydantic-validated universe,
  providers, cache dir, sample boundaries, execution timezone, trading
  calendar, validation tolerances, seeds, logging, OOS access permissions;
  deterministic config hashing.
- **OOS gate** (`gate.py`): ordinary commands cannot fetch or load data on/
  after 2022-01-01; dual authorization (config flag with written reason AND
  `QUANTFOLIO_ALLOW_OOS` token) required; enforced at fetch-request AND
  frame-load level; tested including both single-control refusal paths.
- **Provider interface** (`providers/`): vendor-neutral `DailyBars` contract
  (raw OHLCV, adjusted where available, dividends, splits, retrieval
  timestamp, request metadata, timezone handling, adjustment mode); Yahoo
  direct chart-API adapter (raw+adjusted+events) and Stooq CSV adapter
  (fully-adjusted cross-check); retry with exponential backoff; a failed
  symbol fails the whole fetch (no silent partial data).
- **Immutable snapshots** (`snapshots/store.py`): content-addressed IDs from
  canonical serialization; manifest with provider, symbols, requested/actual
  ranges, retrieval timestamp, file hashes, row counts, schema, timezone,
  adjustment mode, missing-session and corporate-action summaries, validation
  status, config hash, code version; identical refetch reuses, conflicting
  content raises, load verifies hashes.
- **Validation** (`validation/checks.py`): schema, monotonic/unique dates,
  OHLC relations, nonnegative prices/volume, missing sessions vs XNYS
  calendar, zero-volume, stale prices, extreme returns classified against
  corporate actions (not blanket-rejected), split consistency, dividend
  plausibility, adjusted-vs-raw total-return identity (catches double-counted
  and dropped distributions), inception verification.
- **Reconciliation** (`validation/reconcile.py`): cross-provider total-return
  comparison with per-day tolerance, breach-fraction and hard-cap criteria;
  machine-readable JSON + human-readable text reports; symbol-on-one-side is
  itself a failure.
- **Eligibility** (`eligibility.py`): verified availability table (first raw/
  adjusted/dividend/volume dates, gaps, declared inception, simulation
  eligibility date); pre-inception trading prohibition.
- **CLI** (`cli.py`): `quantfolio fetch | validate | reconcile |
  inspect-snapshot | availability`; nonzero exit on material failure.

## Tests

- **89 deterministic tests, all passing**; coverage 95% of `src/quantfolio`.
  Live-provider tests are marked `integration` and excluded from CI.
- Covered as required: deterministic snapshot hashing; snapshot immutability
  (read-only modes + hash-verified loads + tamper detection); duplicate-date
  and non-monotonic-date rejection; missing-session detection; stale-price
  detection; bad-OHLC detection; split handling (consistent pass, inconsistent
  error); dividend handling; dividend double-count detection AND
  dropped-dividend detection; provider timezone normalization; dynamic asset
  eligibility; pre-inception prohibition; OOS gate (clamp, truncate, dual
  authorization, CLI-level "provider never even asked for OOS dates");
  cross-provider discrepancy failure (hard cap + breach fraction + one-sided
  symbol); retry/backoff behavior; no-silent-partial-data; configuration
  hashing; CLI failure codes; Stooq challenge-page rejection; Yahoo error
  payload rejection.
- **No strategy backtests were run.** No profitability conclusions exist.

## Decisions made

- D1–D10 DECIDED as amended by owner (see DECISIONS.md); D13 accounting
  methodology; D14 exact benchmark definitions.

## Open risks / blockers

- **B1 (BLOCKER, exit gate):** both live providers are unreachable from this
  execution environment's egress IP (Yahoo HTTP 429 on query1+query2; Stooq
  serves a JS browser-verification challenge instead of CSV). The live
  11-symbol fetch → validate → reconcile → availability-table run has NOT
  happened; provider agreement is NOT claimed. Details in
  docs/DATA_SOURCES.md. Four retries across ~2.5 hours (≈20:35Z, 21:55Z,
  22:10Z, 23:10Z on 2026-07-24) all failed — the block is persistent, not
  transient. ESCALATED TO OWNER; awaiting a decision between: (a) run
  `uv run quantfolio fetch` once from the owner's own network and share the
  snapshot directory, or (b) provide a free Tiingo API key so a keyed
  adapter can be added behind the existing provider interface.
- M2 (adjusted-price point-in-time instability) mitigated by snapshot pinning
  and raw+distribution accounting basis; residual risk documented.
- M5 (universe survivorship-by-choice) unchanged; mitigations unchanged.
- Empirical canonical-source selection (D1) pending B1 resolution.

## Exact next action

BLOCKED ON OWNER (B1): choose owner-network fetch or Tiingo key. On
unblock: fetch both providers 1990→2021-12-31, `validate`, `reconcile`,
`availability`; commit reports; empirically confirm or revise the
canonical-source choice; then declare Phase 1 complete. Phase 2 (backtest
engine + synthetic verification) does not start until Phase 1's exit gate
closes, unless the owner directs parallel work.
