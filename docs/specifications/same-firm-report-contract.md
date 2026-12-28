# Same-Firm Over-Time Report Contract

Same-firm over-time reports summarize a company's longitudinal feature histories
and scorecard movement. They are reporting surfaces over existing time-series
views and scorecard runs; they do not extract new feature values, create lens
weights, or decide research-state transitions.

The schema-backed contract lives in `schemas/same-firm-report.schema.json`.

## Required Fields

| Field | Purpose |
|---|---|
| `same_firm_report_id` | Stable repository-local identifier for the report. |
| `company_id` | Stable company identity key represented by the report. |
| `analysis_date` | Date the report was produced. |
| `report_period_start` | Earliest date represented by the report window. |
| `report_period_end` | Latest date represented by the report window. |
| `scorecard_run_ids` | Scorecard runs compared or summarized by the report. |
| `time_series_ids` | Same-firm time-series views summarized by the report. |
| `material_evidence_ids` | Evidence records materially represented in the report. |
| `material_feature_ids` | Feature records materially represented in the report. |
| `source_ids` | Source-ledger records represented by material evidence or features. |
| `dimension_movement_summary` | Scorecard dimension movement with lineage and rationale. |
| `feature_history_summaries` | Feature-history summaries with time-series lineage and caveats. |
| `confidence_summary` | Source, extraction, interpretation, freshness, and coverage limits. |
| `comparability_summary` | Same-firm caveats that constrain longitudinal interpretation. |
| `source_freshness_summary` | Source-ledger freshness and extraction-readiness caveats. |
| `material_caveats` | Required caveats before the report can support decisions. |
| `report_notes` | Human-readable scope and report context. |

At least one scorecard run and one time-series view must be present.

## Movement Summary Fields

Each `dimension_movement_summary` entry contains:

- `dimension`
- `prior_assessment`
- `current_assessment`
- `movement`
- `scorecard_run_ids`
- `evidence_ids`
- `feature_ids`
- `time_series_ids`
- `rationale`

The `movement` value is directional and limited to `improved`, `weakened`,
`stable`, or `insufficient_evidence`.

## Feature History Summary Fields

Each `feature_history_summaries` entry contains:

- `feature_key`
- `time_series_id`
- `period_start`
- `period_end`
- `observation_count`
- `direction`
- `evidence_ids`
- `feature_ids`
- `confidence_notes`
- `comparability_notes`

The `direction` value is descriptive and limited to `improved`, `weakened`,
`stable`, `mixed`, or `insufficient_evidence`.

## Separation Rules

- Same-firm reports do not own feature extraction, source retrieval, entity
  normalization, or time-series grouping.
- Same-firm reports do not contain lens weights, action recommendations,
  current or proposed research states, or research-state transitions.
- Same-firm reports must carry confidence, comparability, and source-freshness
  caveats forward from scorecard runs and time-series views.
- Same-firm reports must not interpolate missing periods or hide restatement and
  coverage caveats.
- Decision outputs may consume same-firm reports, but they must still satisfy
  `docs/specifications/decision-output-contract.md`.
