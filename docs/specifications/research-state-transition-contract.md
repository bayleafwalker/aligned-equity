# Research-State Transition Contract

Research-state transitions describe a proposed movement between allowed research
states after a scorecard run and material evidence have been reviewed. They are
state-change records over scorecard evidence; they do not create new evidence,
recompute scorecards, or publish decision recommendations.

The schema-backed contract lives in
`schemas/research-state-transition.schema.json`. Runtime transition validation
lives in `aligned_equity.research_states.validate_research_state_transition`.

## Required Fields

| Field | Purpose |
|---|---|
| `transition_id` | Stable repository-local identifier for the transition record. |
| `company_id` | Stable company identity key represented by the transition. |
| `analysis_date` | Date the transition was produced. |
| `current_research_state` | State before the transition. |
| `proposed_research_state` | State after the transition. |
| `scorecard_run_id` | Scorecard run that supports the transition. |
| `triggering_evidence_ids` | Evidence records that materially triggered the transition. |
| `scorecard_dimension_changes` | Dimension-level changes supporting the transition. |
| `event_override_flag` | Whether a sparse enforcement or legal event override is involved. |
| `confidence_summary` | Source, extraction, interpretation, freshness, and coverage limits. |
| `comparability_summary` | Caveats that constrain state-change interpretation. |
| `transition_rationale` | Human-readable rationale for the proposed transition. |

## Allowed Transitions

| From | To |
|---|---|
| `watch` | `long_term_candidate`, `dislocation_candidate`, `thesis_weakened`, `deteriorating`, `avoid` |
| `long_term_candidate` | `thesis_strengthened`, `thesis_weakened`, `watch`, `deteriorating`, `avoid` |
| `dislocation_candidate` | `thesis_strengthened`, `thesis_weakened`, `watch`, `deteriorating`, `avoid` |
| `thesis_strengthened` | `long_term_candidate`, `watch`, `thesis_weakened`, `deteriorating` |
| `thesis_weakened` | `watch`, `deteriorating`, `avoid`, `thesis_strengthened` |
| `deteriorating` | `watch`, `avoid`, `thesis_weakened` |
| `avoid` | `watch` |

JSON Schema validates field shape and allowed state values. Runtime validation
enforces the transition vocabulary above.

## Separation Rules

- Research-state transitions do not contain lens weights or action
  recommendations.
- Transitions must link to a scorecard run and material triggering evidence.
- Sparse legal or enforcement events remain event overrides, not a primary
  scored axis.
- A transition record cannot be a no-op; unchanged research states should remain
  part of the current decision or watchlist context.
