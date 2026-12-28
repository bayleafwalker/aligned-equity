# Private Publication Review Fixture

Fixture data:
`fixtures/private-publications/phase4-private-publication-rows.json`

This fixture gives reviewers one coherent private publication flow without live
ingestion:

1. `scorecard-example-2026-04-25` assesses `example-company` on
   `governance and accountability`.
2. `same-firm-report-example-2026-04-25` summarizes the same-firm feature
   history and carries the scorecard movement forward.
3. `lens-output-investment-example-2026-04-25` applies the investment lens to
   the validated scorecard without adding new evidence or state movement.
4. `transition-example-2026-04-25` proposes a research-state transition from
   `watch` to `long_term_candidate`.

## Shared Lineage

| Surface | Row ID | Shared lineage |
|---|---|---|
| Scorecard run | `scorecard-example-2026-04-25` | `evidence-governance-2025`, `feature-board-independence-2025`, `series-board-independence`, `source-annual-report-2025` |
| Same-firm report | `same-firm-report-example-2026-04-25` | References `scorecard-example-2026-04-25` and carries the same evidence, feature, time-series, and source IDs. |
| Lens output | `lens-output-investment-example-2026-04-25` | References `scorecard-example-2026-04-25` and carries the same material evidence, feature, and time-series IDs. |
| Research-state transition | `transition-example-2026-04-25` | References `scorecard-example-2026-04-25` and uses `evidence-governance-2025` as triggering evidence. |

## Review Focus

- The fixture is private read-model data. Curated public examples live in
  `fixtures/curated-publications/phase4-curated-public-output-rows.json`.
- Scorecard rows preserve material evidence, feature, time-series, source,
  confidence, comparability, and freshness fields.
- Same-firm report rows summarize movement and feature history without adding a
  lens recommendation or state transition.
- Lens output rows apply a decision context to a referenced scorecard without
  creating scorecard facts, evidence, or research-state transitions.
- Research-state rows propose a transition only after referencing a material
  scorecard run and triggering evidence.
- HLA metadata can describe scorecard, lens-output, and research-state rows, but
  the fixture does not require homelab-analytics at runtime.

## Local Checks

Run:

```bash
uv run pytest tests/test_publication_fixtures.py
```

The tests validate each private row against its surface contract, run
`validate_private_publication_bundle` for cross-surface references, and validate
curated public rows against `validate_curated_public_output`.
