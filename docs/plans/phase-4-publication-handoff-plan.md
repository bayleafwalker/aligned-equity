# Phase 4 Publication Handoff Sprint

Sprint: `oulu-publication-handoff`

## Goal

Turn the Phase 3 scorecard, lens, same-firm report, and research-state contracts
into reviewable publication surfaces without making homelab-analytics a runtime
dependency of the core package.

## Handoff Inputs

- `schemas/scorecard-run.schema.json`
- `schemas/lens-output.schema.json`
- `schemas/same-firm-report.schema.json`
- `schemas/research-state-transition.schema.json`
- `packages/aligned_equity/hla_publications.py`
- `docs/specifications/hla-publication-contract-spike.md`
- `docs/sprint-snapshots/sprint-current.txt`
- `docs/knowledge/knowledge-base.md`

## Proposed Scope

- Define the first private publication read-model fixtures for scorecards,
  same-firm reports, and research-state transitions.
- Add cross-surface validation for references between scorecard runs, lens
  outputs, same-firm reports, and research-state transitions.
- Decide whether Phase 4 registers real HLA publication metadata only, or a
  minimal import-safe publication adapter behind
  `aligned_equity.integrations.homelab_analytics`.
- Add reviewer-facing examples for one same-firm longitudinal flow from feature
  history to scorecard run to report to research-state transition.
- Keep curated public outputs secondary until private read models and contract
  tests are stable.

## Out Of Scope

- New source ingestion jobs, scrapers, vendor feeds, or source-family additions.
- Numeric rankings, valuation outputs, or predictive claims.
- HLA as a required core package dependency.
- Causal-effect publication claims without a separate causal-design contract.

## Work Items

| Item | Track | Deliverable |
|---|---|---|
| #31 | workflow | Open `oulu-publication-handoff` sprint packet and seed sprintctl items. |
| #32 | publication | Define private publication fixture rows for scorecard, report, and transition surfaces. |
| #33 | validation | Add cross-surface reference validation for scorecard/report/state payloads. |
| #34 | platform | Spike the minimal HLA publication adapter boundary while keeping hooks import-safe. |
| #35 | review | Add reviewer fixtures that exercise one longitudinal company flow. |
| #36 | testing | Extend `make verify-fast` coverage for publication fixture and adapter checks. |

## Acceptance

- Publication fixtures preserve evidence, feature, time-series, source,
  confidence, comparability, and freshness lineage.
- Cross-surface validation rejects references to missing or non-material upstream
  records.
- HLA-facing code remains optional and import-safe without homelab-analytics on
  `PYTHONPATH`.
- Reviewers can inspect one end-to-end longitudinal example without needing live
  ingestion.
- Documentation clearly separates private read models from curated public
  outputs.

## Verification Plan

- Run focused schema and publication tests while editing.
- Run `make hla-contract-check` for any HLA metadata or adapter change.
- Run `make verify-fast` before closing each implementation item and before any
  PR handoff.
- Refresh `docs/sprint-snapshots/sprint-current.txt` only after the next live
  sprint is opened in `sprintctl`.

## Review Notes

- Review the Phase 3 contracts first; Phase 4 should not revise contract
  boundaries unless a test fixture exposes a real inconsistency.
- Treat HLA registration as an integration boundary, not a reason to add runtime
  dependencies to the core package.
- Prefer one complete private longitudinal fixture over multiple shallow
  publication examples.
