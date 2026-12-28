# Curated Public Output Contract

Curated public outputs summarize private publication rows for external sharing.
They reference private scorecard, same-firm report, and research-state transition
rows without exposing raw source payloads or creating rankings, valuations,
causal-effect claims, or action recommendations.

The schema-backed contract lives in
`schemas/curated-public-output.schema.json`.

## Required Fields

| Field | Meaning |
|---|---|
| `curated_output_id` | Stable identifier for the curated public output row. |
| `company_id` | Stable company identity key inherited from the private rows. |
| `analysis_date` | Date the curated output was produced. |
| `output_scope` | Scorecard, same-firm report, research-state, or combined summary scope. |
| `private_publication_refs` | Private scorecard, report, and transition row IDs summarized by the output. |
| `headline` | Short public heading for the curated summary. |
| `summary` | Public narrative summary. |
| `dimension_summaries` | Dimension-level public summaries derived from scorecard or report rows. |
| `research_state_summary` | Optional state-transition summary when the output includes a transition. |
| `lineage_summary` | Reviewable evidence, feature, time-series, and source IDs carried forward as identifiers only. |
| `confidence_summary` | Public confidence caveats inherited from private rows. |
| `comparability_summary` | Same-firm and cross-firm caveats inherited from private rows. |
| `freshness_summary` | Public source-freshness caveats inherited from private rows. |
| `redaction_summary` | Categories removed from the public output and rationale for removal. |
| `public_notes` | Scope notes for reviewers and public readers. |

## Boundary Rules

- Curated outputs reference private publication rows; they do not recompute
  scorecards, same-firm reports, or research-state transitions.
- `lineage_summary` keeps IDs for evidence, features, time-series views, and
  sources reviewable, but does not include raw source text, source payloads, or
  unpublished private notes.
- Dimension summaries may carry directional assessments and movement language
  from private rows, but must not introduce numeric rankings or valuation
  claims.
- Research-state summaries may describe a validated state transition, but must
  not turn that transition into an action recommendation.
- Redaction categories are explicit so downstream validation can reject outputs
  that omit raw payloads silently or add unsupported public claims.

## Out Of Scope

- Live public publishing jobs, UI rendering, or HLA runtime registration.
- New source ingestion, evidence extraction, or feature extraction.
- Public ranking tables, valuation estimates, price targets, or predictive
  claims.
- Causal-effect language beyond the separate decision-output causal guardrail.
