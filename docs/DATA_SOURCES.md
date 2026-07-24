# Data Sources: Capabilities, Limitations, and Reproducibility Risks

Status: Phase 1. Neither vendor below is contractual or institutionally
authoritative; both are acceptable for research/paper phases only (D1).
A paid, contractual source is required before any live capital.

## Yahoo Finance (candidate canonical research source)

- **Access:** public v8 chart API (`query1.finance.yahoo.com/v8/finance/chart/`),
  implemented as a direct `requests` client (`providers/yahoo.py`).
  The yfinance library was rejected in this environment: v1.5.2 hard-depends
  on curl_cffi browser-TLS impersonation, which the egress proxy terminates.
- **Delivers:** raw (unadjusted) daily OHLCV, separate adjusted close,
  dividend cash amounts by ex-date, split ratios. This is the only free source
  in the pair that can support institutional accounting (D13).
- **Timezone:** timestamps are unix seconds; the response's
  `exchangeTimezoneName` is used to derive exchange-local session dates.
- **Adjustment methodology:** adjusted close is back-adjusted for splits and
  dividends (proportional method). IMPORTANT reproducibility risk: each new
  dividend rescales the entire adjusted history, so adjusted series are NOT
  point-in-time stable across retrievals. Mitigation: immutable snapshots pin
  what was seen; signals recomputed per snapshot; the raw+distribution
  construction (which is point-in-time stable) is the accounting basis.
- **Known risks:** aggressive IP-level rate limiting (HTTP 429) — currently
  blocking this execution environment entirely; occasional null rows on
  halts; silent historical revisions; no SLA; terms permit personal use only.

## Stooq (independent cross-check source)

- **Access:** CSV endpoint `stooq.com/q/d/l/?s=<sym>.us&i=d` (`providers/stooq.py`).
- **Delivers:** split+dividend pre-adjusted daily OHLCV ONLY. No raw prices,
  no dividend records, no split records via this endpoint.
- **Consequence:** structurally unable to support execution accounting;
  confined to total-return/price-movement cross-checking
  (`adjustment_mode="fully_adjusted_only"`), where its independence from
  Yahoo's data pipeline is exactly what makes it valuable.
- **Timezone:** dates are US-exchange-local session dates.
- **Known risks:** anti-bot JavaScript challenge pages served instead of CSV
  (currently blocking this execution environment); daily request limits;
  adjusted-only history can be silently re-based by new distributions;
  free-for-personal-use licensing — cached snapshots are local and gitignored,
  never redistributed.

## Current environment blocker (B1)

As of 2026-07-24, both endpoints are unreachable from this container's shared
egress IP (Yahoo 429 on query1 and query2; Stooq JS-challenge interstitial).
The adapters, retry/backoff, snapshot store, validation battery, and
reconciliation harness are fully implemented and tested against synthetic and
scripted-response fixtures, including the exact observed failure bodies (a
429 retry sequence; the challenge-page HTML is rejected as unparseable rather
than mis-ingested). The live 11-symbol fetch → validate → reconcile →
availability-table run remains blocked; it is the single outstanding Phase 1
exit-gate item. No provider agreement is claimed until it has actually run.

## Non-negotiables encoded in the data layer

- Fetches are clamped and loads truncated at the untouched-OOS boundary
  (2022-01-01) without dual authorization (config flag + env token); tested.
- A failed symbol fails the whole universe fetch — no silent partial data.
- Snapshots are immutable and content-addressed; identical refetches reuse,
  divergent content under one ID raises, load verifies file hashes.
- Vendor data is never repaired in place; validation reports, humans decide.
