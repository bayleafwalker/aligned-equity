# Aligned Equity Documentation

## Start Here

- `product/vision.md` - product identity, users, and Phase 0 success criteria
- `product/six-month-success-criteria.md` - decision-impact review criteria for six months of use
- `operational-shape.md` - seed operating model, roadmap, and Finland-first direction
- `plans/phase-0-roadmap.md` - concrete initialization-to-first-sprint plan
- `plans/finland-first-useful-evidence-and-decision-impact.md` - source-qualified first Finnish issuer evidence and realized-decision packet.
- `plans/phase-1-ingestion-ledger-sprint.md` - active Phase 1 ingestion-ledger sprint packet
- `plans/phase-3-scorecard-bridge-sprint.md` - closed Phase 3 scorecard bridge sprint packet
- `plans/phase-4-publication-handoff-plan.md` - closed Phase 4 publication and HLA handoff sprint
- `plans/phase-4-curated-output-handoff-plan.md` - candidate Phase 4 curated output handoff plan

## Architecture

- `architecture/evidence-model.md` - evidence classes and source treatment
- `architecture/lens-model.md` - dimensional scorecard, lenses, and research states
- `architecture/homelab-analytics-platform-contract.md` - optional platform integration boundary

## Specifications

- `specifications/finland-source-inventory.md` - Finland-first source spine for Phase 0
- `specifications/phase-1-source-fixture-boundaries.md` - accepted Phase 1 source families and fixture limits
- `specifications/source-ledger-record-spec.md` - source freshness, coverage, retrieval, and comparability contract
- `specifications/entity-identifier-normalization.md` - company, security, and source alias normalization contract
- `specifications/evidence-record-spec.md` - schema-backed evidence fields, confidence, comparability, and override rules
- `specifications/feature-record-spec.md` - deterministic feature fields, lineage, confidence, and comparability contract
- `specifications/time-series-view-contract.md` - same-firm feature history grouping, gaps, restatements, and lineage contract
- `specifications/same-firm-report-contract.md` - same-firm over-time report fields, movement summaries, and report boundaries
- `specifications/curated-public-output-contract.md` - public summary fields, redaction, and private publication lineage boundary
- `specifications/reporting-style-change-detection.md` - disclosure-style and reporting-change feature boundary
- `specifications/remuneration-logic-extraction.md` - deterministic remuneration-policy and realized-pay feature boundary
- `specifications/scorecard-run-spec.md` - scorecard run fields, dimension assessments, lineage, and caveats
- `specifications/lens-output-contract.md` - lens-specific output fields and scorecard-consumption boundaries
- `specifications/lens-scorecard-spec.md` - scorecard dimensions, lens outputs, and research-state transitions
- `specifications/research-state-transition-contract.md` - allowed research-state transition fields and validation boundary
- `specifications/decision-output-contract.md` - decision memo fields, value-of-information notes, and causal guardrails
- `specifications/hla-publication-contract-spike.md` - reserved HLA publications and future contract checks

## Agent Workflow

- `agents/planning.md` - planning-mode checks
- `agents/implementation.md` - implementation-mode checks
- `agents/review.md` - review-mode checks
- `agents/release-ops.md` - release and verification checks

## Research

- **[Bounded Finland-first cases](cases/README.md)** - source-linked, offline examples that exercise the evidence-to-decision contracts

- `soft-leadership-factors.md` - canonical research note on soft leadership and management quality
- `research-notes.md` - stable pointer to the canonical research note

## Fixtures

- `fixtures/private-publication-review-fixture.md` - reviewer guide for the private Phase 4 publication fixture
- `fixtures/curated-publication-review-fixture.md` - reviewer guide for private-to-curated public output fixtures

## Operations

- `runbooks/project-working-practices.md` - default working loops and done criteria
- `runbooks/sprint-and-knowledge-operations.md` - sprintctl and kctl state policy
- `knowledge/README.md` - durable knowledge artifact policy
- `knowledge/knowledge-base.md` - rendered durable knowledge base
- `sprint-snapshots/README.md` - rendered sprint snapshot policy
