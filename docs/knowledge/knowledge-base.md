# Knowledge Base — aligned-equity
Generated: 2026-04-25T12:16:16Z

## Decisions

### Opened vaasa-curated-output as the next active sprint from the curated output handoff plan, with publication schema as the first ready implementation track and guardrail, fixture, docs, and testing items dependency-gated behind it.
Source: track: workflow, sprint: 6
Tags: phase-4, curated-output, sprint

Opened vaasa-curated-output from the curated output handoff plan with publication schema first, followed by guardrails, fixtures, docs, and verification items gated by sprint dependencies.

---

### HLA source freshness metadata covers source-ledger ingestion fields
Source: track: platform, sprint: 2
Tags: source-ledger

Added package-level metadata for aligned_equity_source_freshness and tests that require metadata coverage for every required source-ledger schema field. This keeps ingestion freshness, readiness, comparability, and bias metadata compatible with future HLA publications without adding HLA runtime imports.

---

### Identifier normalization separates company, security, and source aliases
Source: track: entities, sprint: 2
Tags: phase-1

Added schema-backed entity identifier records and a validation helper. Finnish entities require business ID or PRH identity, listed securities require ISIN and MIC, and source aliases map accepted source families back to stable company IDs without making tickers durable company keys.

---

### Decision outputs now gate ingested evidence readiness
Source: track: product, sprint: 2
Tags: readiness

Added validate_decision_readiness and threaded it into build_decision_output when source-ledger records are supplied. Decision outputs now require source-ledger linkage, matching source families, derived-evidence consistency, ready extraction status, and VOI alignment for stale, unknown, or manual-review sources.

---

### Phase 1 source families accept fixtures before live ingestion
Source: track: sources, sprint: 2
Tags: phase-1

Defined accepted fixture boundaries for each Finland-first source family. Fixtures must use source-ledger records, run without network access, preserve freshness and comparability caveats, and keep people-platform signals auxiliary with bias flags.

---

### Source-ledger records now have runtime validation
Source: track: ingestion, sprint: 2
Tags: ingestion

Added aligned_equity.source_ledger.validate_source_ledger_record to validate source-ledger schema payloads and enforce Phase 1 guardrails: people-platform sources need bias flags, and not-ready sources cannot link derived evidence IDs.

---

### Opened Phase 1 ingestion-ledger sprint
Source: track: workflow, sprint: 2
Tags: ingestion

Created helsinki-ingestion-ledger as the Phase 1 sprint for source-ledger, source-family, identifier-normalization, validation-helper, readiness-gate, and HLA metadata work. The scope explicitly excludes live ingestion jobs, numeric scoring, and HLA runtime dependencies.

---

### Source ledger is a separate contract before evidence extraction
Source: track: evidence, sprint: 2
Tags: phase-1

Added a schema-backed source-ledger record specification for retrieval method, freshness, coverage, source confidence, extraction readiness, comparability, and bias flags. Source-ledger records describe accepted source material before derived evidence records and explicitly exclude live ingestion jobs or extracted feature values.

---

### Decision memo HLA metadata prepared
Source: track: platform, sprint: 1
Tags: hla, publication-metadata

Added package-level semantic metadata for aligned_equity_decision_memo and tests that require metadata coverage for every required decision-output schema field.

---

### Decision outputs are now a contract surface
Source: track: product, sprint: 1
Tags: decision-quality, contract

The decision memo schema, validation helper, VOI assessment enum, and causal-design guardrail implement the knowledge-base assessment without introducing numeric predictive scoring.

---

### Evidence-to-decision vertical slice implemented
Source: track: evidence, sprint: 1
Tags: evidence, decision-quality

Added schema-backed normalized evidence validation and a deterministic builder that carries material evidence IDs, confidence summaries, and comparability summaries into decision-output validation without adding ingestion or numeric scoring.

---

### Phase 0 starts with specification artifacts before ingestion dependencies
Source: sprint: 1
Tags: phase-0, evidence-model, ingestion

The Finland evidence spine is captured as source inventory, evidence record, lens scorecard, HLA publication spike, and six-month decision-impact docs. This preserves the architecture rule that ingestion-heavy dependencies wait for accepted ingestion work.

---

### Copied HLA working-process model
Source: track: workflow, sprint: 1
Tags: workflow, dispatch

Aligned Equity adopted the fuller homelab-analytics source-of-truth, dispatch, claim, snapshot, and closeout workflow shape while preserving Finland-first architecture boundaries.

---

### Onboard HLA-style workflow without importing HLA runtime dependencies
Source: sprint: 1
Tags: workflow, hla-boundary, phase-0

Aligned Equity adopted repo-local sprintctl and kctl workflow targets, agent mode guides, and reusable skills from the homelab-analytics operating model while keeping the core package independently installable and HLA integration behind the manifest and no-op hooks.

---

## Patterns

### Closeout review fixed two usability blockers: installed wheels now include schema resources with repo/package drift validation, and runtime validators enforce JSON Schema date formats while curated public outputs must match referenced private dimension and research-state rows.
Source: sprint: 6
Tags: closeout, installability, validation

Closeout review fixed two usability blockers: installed wheels now include schema resources with repo/package drift validation, and runtime validators enforce JSON Schema date formats while curated public outputs must match referenced private dimension and research-state rows.

---

### Curated public output validation now layers schema checks with private-row reference checks, company matching, material lineage constraints, required raw-payload and ranking redaction categories, and a small forbidden-phrase guardrail for public valuation, ranking, and action-recommendation claims.
Source: track: guardrails, sprint: 6
Tags: phase-4, curated-output, validation

Curated public output validation layers schema checks with private row references, company matching, material lineage constraints, required raw-payload and ranking redactions, forbidden valuation/ranking/action phrases, and checks that public dimension and state summaries match referenced private rows.

---

### The curated public output fixture is a separate public publication artifact derived from the private longitudinal scorecard, same-firm report, and research-state rows, allowing fixture tests to validate public lineage and redaction without widening the private publication bundle shape.
Source: track: fixtures, sprint: 6
Tags: phase-4, curated-output, fixtures

Curated public output fixtures are separate public artifacts derived from private longitudinal rows, so tests can validate public lineage and redaction without widening the private publication bundle shape.

---

### Curated public output is now a schema-backed publication contract that references private scorecard, same-firm report, and research-state rows while carrying reviewable lineage IDs, redaction categories, and public confidence, comparability, and freshness caveats without raw source payload fields.
Source: track: publication, sprint: 6
Tags: phase-4, curated-output, publication-contract

Curated public outputs are schema-backed publication rows that reference private scorecard, same-firm report, and research-state rows while exposing only reviewable lineage IDs, redaction categories, and public caveats.

---

### Phase 4 publication fixture and adapter checks are covered by focused tests for private publication rows, cross-surface bundle validation, and HLA metadata registration, and those tests run under make verify-fast with repository and HLA contract validation.
Source: track: testing, sprint: 5
Tags: testing, publication, hla

Phase 4 publication fixture and adapter checks are covered by focused tests for private publication rows, cross-surface bundle validation, and HLA metadata registration. Keep those tests under make verify-fast alongside repository and HLA contract validation.

---

### The HLA integration boundary now exposes publication metadata through import-safe iterator and duck-typed registry registration hooks, registering only when a registry supports register_publication_metadata and importing no homelab-analytics runtime package.
Source: track: platform, sprint: 5
Tags: hla, integration-boundary, metadata

The HLA integration boundary can expose publication metadata through import-safe iterator and duck-typed registry registration hooks. Register only when a registry supports register_publication_metadata, and do not import homelab-analytics in the core package.

---

### Reviewer-facing publication fixture documentation now maps the private scorecard, same-firm report, and research-state transition rows through shared lineage so reviewers can inspect the longitudinal flow without live ingestion or HLA runtime dependencies.
Source: track: review, sprint: 5
Tags: review, fixtures, lineage

Reviewer-facing publication fixture documentation should map private scorecard, same-firm report, and research-state transition rows through shared lineage so reviewers can inspect the longitudinal flow without live ingestion or HLA runtime dependencies.

---

### Private publication bundle validation layers cross-surface checks over schema validation so same-firm reports and research-state transitions can only reference known scorecard runs and material scorecard evidence, features, and time-series IDs.
Source: track: validation, sprint: 5
Tags: validation, publication, lineage

Private publication bundle validation should layer cross-surface checks over schema validation so same-firm reports and research-state transitions can only reference known scorecard runs and material scorecard evidence, features, and time-series IDs.

---

### Phase 4 publication handoff sprint starts from private publication fixtures, cross-surface validation, and optional HLA adapter boundaries over the completed Phase 3 contracts, with curated public outputs kept secondary until private read models are stable.
Source: track: workflow, sprint: 5
Tags: phase-4, publication, hla

Phase 4 publication handoff starts from private publication fixtures, cross-surface validation, and optional HLA adapter boundaries over the completed Phase 3 contracts. Keep curated public outputs secondary until private read models are stable.

---

### Private publication fixtures now cover one coherent scorecard, same-firm report, and research-state transition flow as static contract data, validating rows against existing schemas and HLA field metadata without registering runtime HLA publications.
Source: track: publication, sprint: 5
Tags: fixtures, publication, contracts

Private publication fixtures should cover one coherent scorecard, same-firm report, and research-state transition flow as static contract data. Validate rows against existing schemas and HLA field metadata without registering runtime HLA publications.

---

### HLA publication metadata now covers scorecard and research-state transition surfaces by required schema field while preserving import-safe no-op integration hooks and no core homelab-analytics dependency.
Source: track: platform, sprint: 4
Tags: hla, metadata, scorecards

HLA publication metadata for scorecard and research-state transition surfaces should cover every required schema field while preserving import-safe no-op integration hooks and avoiding a core homelab-analytics runtime dependency.

---

### Same-firm reports are downstream publication contracts over time-series views and scorecard runs: they summarize feature histories, dimension movement, lineage, freshness, confidence, and comparability without creating lens weights, action recommendations, or research-state transitions.
Source: track: reports, sprint: 4
Tags: reports, time-series, scorecards

Same-firm reports are downstream publication contracts over time-series views and scorecard runs. They summarize feature histories, dimension movement, lineage, freshness, confidence, and comparability without creating lens weights, action recommendations, or research-state transitions.

---

### Research-state transitions now have a schema-backed payload and runtime validator for the allowed transition vocabulary, keeping no-op and unsupported transitions out of downstream decision surfaces.
Source: track: states, sprint: 4
Tags: research-state, validation

Research-state transitions use a schema-backed payload plus runtime validation for the allowed transition vocabulary. This keeps no-op and unsupported state changes out of downstream decision surfaces while preserving scorecard and triggering-evidence lineage.

---

### Lens outputs are downstream of scorecard runs: they apply a matching decision context, emphasize existing scorecard dimensions, and carry material lineage and caveats without creating research-state transitions or numeric predictive claims.
Source: track: lenses, sprint: 4
Tags: lenses, scorecards, contracts

Lens outputs are downstream of scorecard runs. They apply a matching decision context, emphasize existing scorecard dimensions, and carry material lineage and caveats without creating research-state transitions, separate evidence vocabularies, or numeric predictive claims.

---

### Scorecard runs consume evidence, feature records, and same-firm time-series views into directional dimension assessments while preserving material lineage, source freshness, confidence, and comparability caveats before lens or state-transition logic.
Source: track: scorecards, sprint: 4
Tags: scorecards, lineage, contracts

Scorecard runs consume evidence records, deterministic feature records, and same-firm time-series views into directional dimension assessments. They must preserve material evidence, feature, source, time-series, freshness, confidence, and comparability caveats before lens or state-transition logic.

---

### Scorecard validation layers semantic checks over the scorecard-run JSON Schema for duplicate dimensions and dimension links that must be material to the scorecard run.
Source: track: scorecards, sprint: 4
Tags: scorecards, validation

Scorecard validation should layer semantic checks over JSON Schema where schema shape is insufficient. Current examples are duplicate dimension rejection and checks that dimension evidence, feature, and time-series links are material to the scorecard run.

---

### Phase 3 scorecard bridge sprint separates scorecard contracts, lens outputs, same-firm reports, state transitions, and HLA metadata so scorecard work can build on feature/time-series contracts without introducing numeric scoring or ingestion scope.
Source: track: workflow, sprint: 4
Tags: phase-3, scorecards, contracts

Phase 3 scorecard bridge work should keep scorecard contracts, lens outputs, same-firm reports, research-state transitions, and HLA metadata as separate surfaces. This lets scorecard work consume the feature/time-series spine without introducing numeric scoring, ingestion scope, or decision-publishing behavior early.

---

### Remuneration-logic extraction is bounded to deterministic feature records for policy design and realized-pay logic; it records criteria, horizons, clawback terms, effective dates, realized-pay comparison periods, and explanation specificity without asserting incentive alignment or causality.
Source: track: remuneration, sprint: 3
Tags: remuneration, features, causal-guardrails

Remuneration-logic extraction is bounded to deterministic feature records for policy design and realized-pay logic. It records criteria, horizons, clawback terms, effective dates, realized-pay comparison periods, and explanation specificity without asserting incentive alignment or causality.

---

### Feature-record and same-firm time-series HLA publication surfaces are reserved with package-level semantic metadata; integration hooks remain import-safe and no-op until a later implementation sprint registers real HLA publications.
Source: track: platform, sprint: 3
Tags: hla, publication-metadata, features

Feature-record and same-firm time-series HLA publication surfaces are reserved with package-level semantic metadata. Keep integration hooks import-safe and no-op until a later implementation sprint registers real HLA publications.

---

### Reporting-style change detection emits deterministic disclosure_style and reporting_change feature records from same-firm disclosure shifts; omissions, boilerplate, specificity, corrections, and contradictions remain feature evidence, not scorecard judgments.
Source: track: evidence, sprint: 3
Tags: features, reporting-style, evidence

Reporting-style change detection emits deterministic disclosure_style and reporting_change feature records from same-firm disclosure shifts. Omissions, boilerplate, specificity changes, corrections, restatements, and contradictions are feature evidence for review, not direct scorecard judgments about candor or management quality.

---

### Same-firm time-series views are a read model over validated feature records; they own grouping, ordering, gap notes, restatement exposure, lineage roll-ups, and comparability caveats, but not scorecard dimensions or lens outputs.
Source: track: features, sprint: 3
Tags: features, time-series, comparability

Same-firm time-series views are read models over validated feature records. They own grouping, ordering, gap notes, restatement exposure, lineage roll-ups, and comparability caveats, but they must not contain scorecard dimensions, lens weights, research-state transitions, or decision recommendations.

---

### Feature validation layers semantic checks over JSON Schema for value-type coupling, period pair completeness, and auxiliary people-signal bias flags.
Source: track: features, sprint: 3
Tags: features, validation

Feature validation uses JSON Schema for structural shape and a semantic helper for value-type coupling, period-pair completeness, and auxiliary people-signal bias flags. Keep feature-specific semantics in aligned_equity.features rather than expanding generic repository validation.

---

### Feature records preserve extraction-rule identity and evidence/source lineage while carrying evidence comparability forward for longitudinal use.
Source: track: features, sprint: 3
Tags: features, lineage, comparability

Feature records preserve extraction-rule identity plus evidence and source lineage while carrying confidence and comparability fields forward. Longitudinal views and scorecards should consume those fields instead of recomputing or hiding lineage caveats.

---

## References

### Reviewer documentation now separates private publication fixtures from curated public fixtures and explains the private-to-curated boundary: private row references, summarized lineage IDs, explicit redactions, no raw payload exposure, and no action, valuation, or ranking claims.
Source: track: docs, sprint: 6
Tags: phase-4, curated-output, review

Reviewer documentation separates private publication fixtures from curated public fixtures and explains private row references, summarized lineage IDs, explicit redactions, no raw payload exposure, and no action, valuation, or ranking claims.

---

### Curated output coverage now runs under make verify-fast through schema contract tests, publication fixture tests, repository validation, and HLA contract checks; focused schema and publication tests pass before the broad verify target.
Source: track: testing, sprint: 6
Tags: phase-4, verification

Curated output coverage runs under make verify-fast through schema contract tests, publication fixture tests, repository validation, and HLA contract checks; focused schema and publication tests pass before the broad verify target.

---
