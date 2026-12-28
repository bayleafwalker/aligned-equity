# Phase 4 Curated Output Handoff Plan

Candidate sprint: `vaasa-curated-output`

## Goal

Define the boundary between private publication read models and curated public
outputs so Aligned Equity can share scorecard/report/state surfaces without
exposing raw source payloads, overclaiming evidence, or adding numeric rankings.

## Handoff Inputs

- `fixtures/private-publications/phase4-private-publication-rows.json`
- `docs/fixtures/private-publication-review-fixture.md`
- `packages/aligned_equity/publications.py`
- `packages/aligned_equity/integrations/homelab_analytics.py`
- `packages/aligned_equity/hla_publications.py`
- `docs/specifications/decision-output-contract.md`
- `docs/specifications/same-firm-report-contract.md`
- `docs/specifications/research-state-transition-contract.md`

## Proposed Scope

- Specify curated-public-output fields for scorecard/report/state summaries.
- Define redaction and summarization rules for source, evidence, feature, and
  time-series lineage.
- Add guardrails that prevent curated outputs from introducing numeric rankings,
  valuation claims, causal-effect claims, or action recommendations outside the
  decision-output contract.
- Extend the private publication fixture with one curated output example derived
  from the existing private rows.
- Add tests proving curated output rows preserve enough lineage for review while
  excluding raw source payload assumptions.

## Out Of Scope

- Live publication jobs or user-facing application screens.
- New ingestion sources or source-family expansion.
- Public ranking tables, valuation outputs, or predictive claims.
- HLA runtime dependency in the core package.

## Candidate Work Items

| Track | Deliverable |
|---|---|
| workflow | Open `vaasa-curated-output` sprint packet and seed sprintctl items. |
| publication | Specify curated public output schema over private scorecard/report/state rows. |
| guardrails | Add validation for public-output redaction, lineage, and no-ranking constraints. |
| fixtures | Add one curated output fixture derived from the private longitudinal example. |
| docs | Document private-to-curated publication boundaries for reviewers. |
| testing | Extend `make verify-fast` coverage for curated output schema and guardrails. |

## Acceptance

- Curated outputs reference private publication rows rather than raw sources.
- Evidence, feature, time-series, source, confidence, comparability, and
  freshness lineage remains reviewable after summarization.
- Guardrails reject numeric ranking, valuation, causal-effect, or unsupported
  action-recommendation fields.
- Fixture and tests demonstrate one private-to-curated flow without live
  ingestion or HLA runtime dependencies.

## Verification Plan

- Run focused curated-output schema and fixture tests while editing.
- Run `make hla-contract-check` if HLA metadata changes.
- Run `make verify-fast` before closing implementation items or PR handoff.

## Review Notes

- Prefer a narrow curated output contract over a broad public-reporting surface.
- Keep decision recommendations inside `decision-output-contract.md`.
- Treat this sprint as publication-boundary work, not UI, ingestion, ranking, or
  valuation work.
