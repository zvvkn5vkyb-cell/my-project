# PROJECT_STATE

Last updated: 2026-07-24 — end of **Phase 0 (Charter & Planning)**

## Work completed
- Repository inspected: empty repo, branch `claude/systematic-trading-platform-lhnqmt`,
  uv 0.8.17 available (system Python 3.11; uv will provision 3.12).
- `RESEARCH_CHARTER.md`: objective, universe, formal hypotheses H1–H3 with
  falsifiable predictions, benchmarks/baselines, data & execution assumptions,
  locked sample partition (dev→2016 / val 2017–2021 / untouched OOS 2022→),
  anti-overfitting protocol, acceptance criteria A1–A9 and rejection triggers R1–R5.
- `docs/ARCHITECTURE.md`: src-based package layout, module map for all 14
  required subsystems, design rules (one code path, explicit time semantics,
  immutable snapshots, fail-closed, config-over-code).
- `docs/IMPLEMENTATION_PLAN.md`: Phases 0–7 with exit gates; parameter research
  blocked until data + engine test gates pass.
- `DECISIONS.md`: D1–D10 open decisions with recommended defaults and
  consequences; D11–D12 decided (tooling; sample partition).
- `RISKS.md`: methodological (M1–M9), operational (O1–O8), and economic
  (E1–E4) failure modes with planned controls.
- `EXPERIMENTS.csv`: append-only registry schema with trial-counting field for
  deflated-Sharpe accounting.

## Tests passed / failed
- No code exists yet; no tests run. (Nothing claimed as tested.)

## Decisions made
- D11 (Python 3.12 via uv, ruff/mypy/pytest), D12 (sample partition locked
  before any data download). D1–D10 defaulted pending owner review.

## Open risks (top)
- M5 survivorship-by-universe-choice is only mitigable, not removable.
- M2 adjusted-price point-in-time semantics needs careful Phase 1 design.
- Free data sources (D1) are acceptable for research only.

## Exact next action
**Phase 1:** scaffold `pyproject.toml` (uv, Python 3.12) + src layout + lint/type/test
wiring, then implement the data acquisition/cache/validation layer with
dual-source reconciliation, and its unit tests. Do not write signal code yet.
