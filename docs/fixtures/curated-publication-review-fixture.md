# Curated Publication Review Fixture

Fixture data:
`fixtures/curated-publications/phase4-curated-public-output-rows.json`

Private source rows:
`fixtures/private-publications/phase4-private-publication-rows.json`

This fixture shows how one private longitudinal publication flow can become a
curated public output without changing the private read-model rows.

## Private To Curated Flow

| Step | Private row | Public treatment |
|---|---|---|
| Scorecard | `scorecard-example-2026-04-25` | Carries the public dimension assessment and caveats. |
| Same-firm report | `same-firm-report-example-2026-04-25` | Carries movement and feature-history summaries. |
| Research-state transition | `transition-example-2026-04-25` | Carries a state-transition summary without action language. |
| Curated output | `curated-output-example-2026-04-25` | References the private rows and exposes only summarized lineage. |

## Boundary Checks

- Curated rows reference private publication row IDs through
  `private_publication_refs`.
- Public lineage remains reviewable through evidence, feature, time-series, and
  source IDs, but no raw source payload is exposed.
- Redaction categories explicitly state that raw payloads, private notes,
  source-locator details, and valuation or ranking claims are excluded.
- The public row can summarize a validated research-state transition, but it
  does not publish an action recommendation.
- The row is same-firm oriented and must not be read as a cross-firm ranking.

## Local Checks

Run:

```bash
uv run pytest tests/test_publication_fixtures.py
```

The tests validate the curated fixture against
`validate_curated_public_output`, which layers the public schema, private row
references, material lineage constraints, required redactions, and public-claim
guardrails.
