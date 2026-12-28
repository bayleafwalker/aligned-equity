from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
from aligned_equity.hla_publications import HLA_PUBLICATION_METADATA
from aligned_equity.publications import (
    validate_curated_public_output,
    validate_private_publication_bundle,
)
from aligned_equity.research_states import validate_research_state_transition
from aligned_equity.scorecards import validate_scorecard_run

REPO_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = REPO_ROOT / "schemas"
FIXTURE_PATH = (
    REPO_ROOT
    / "fixtures"
    / "private-publications"
    / "phase4-private-publication-rows.json"
)
CURATED_FIXTURE_PATH = (
    REPO_ROOT
    / "fixtures"
    / "curated-publications"
    / "phase4-curated-public-output-rows.json"
)


def test_private_publication_fixture_file_has_expected_surfaces() -> None:
    fixture = _fixture()

    assert set(fixture) == {
        "scorecard_runs",
        "same_firm_reports",
        "lens_outputs",
        "research_state_transitions",
    }
    assert fixture["scorecard_runs"]
    assert fixture["same_firm_reports"]
    assert fixture["lens_outputs"]
    assert fixture["research_state_transitions"]


def test_private_scorecard_publication_rows_validate_contracts() -> None:
    for row in _fixture()["scorecard_runs"]:
        assert validate_scorecard_run(row, SCHEMA_DIR) == []
        assert set(row) == set(HLA_PUBLICATION_METADATA["aligned_equity_scorecard"]["fields"])


def test_private_same_firm_report_rows_validate_contract() -> None:
    schema = _schema("same-firm-report.schema.json")

    for row in _fixture()["same_firm_reports"]:
        jsonschema.validate(row, schema)


def test_private_lens_output_rows_validate_contracts() -> None:
    schema = _schema("lens-output.schema.json")

    for row in _fixture()["lens_outputs"]:
        jsonschema.validate(row, schema)
        assert set(row) == set(
            HLA_PUBLICATION_METADATA["aligned_equity_lens_output"]["fields"]
        )


def test_private_research_state_rows_validate_contracts() -> None:
    for row in _fixture()["research_state_transitions"]:
        assert validate_research_state_transition(row, SCHEMA_DIR) == []
        assert set(row) == set(
            HLA_PUBLICATION_METADATA["aligned_equity_research_state"]["fields"]
        )


def test_private_publication_bundle_validates_cross_surface_references() -> None:
    assert validate_private_publication_bundle(_fixture(), SCHEMA_DIR) == []


def test_private_publication_bundle_rejects_unknown_report_scorecard() -> None:
    fixture = _fixture()
    fixture["same_firm_reports"][0]["scorecard_run_ids"] = ["missing-scorecard"]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "same_firm_reports[0] scorecard_run_ids references unknown scorecard run 'missing-scorecard'"
    ]


def test_private_publication_bundle_rejects_unknown_lens_scorecard() -> None:
    fixture = _fixture()
    fixture["lens_outputs"][0]["scorecard_run_id"] = "missing-scorecard"

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "lens_outputs[0] scorecard_run_id references unknown scorecard run 'missing-scorecard'"
    ]


def test_private_publication_bundle_rejects_non_material_lens_feature() -> None:
    fixture = _fixture()
    fixture["lens_outputs"][0]["material_feature_ids"] = ["missing-feature"]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "lens_outputs[0] material_feature_ids must be material to referenced scorecard runs"
    ]


def test_private_publication_bundle_rejects_lens_dimension_absent_from_scorecard() -> None:
    fixture = _fixture()
    fixture["lens_outputs"][0]["material_scorecard_dimensions"] = [
        "conduct and reliability"
    ]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "lens_outputs[0] material_scorecard_dimensions must be present in the referenced scorecard run"
    ]


def test_private_publication_bundle_rejects_non_material_transition_evidence() -> None:
    fixture = _fixture()
    fixture["research_state_transitions"][0]["triggering_evidence_ids"] = [
        "missing-evidence"
    ]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "research_state_transitions[0] triggering_evidence_ids must be material to the referenced scorecard run"
    ]


def test_private_publication_bundle_rejects_non_material_report_movement_feature() -> None:
    fixture = _fixture()
    fixture["same_firm_reports"][0]["dimension_movement_summary"][0]["feature_ids"] = [
        "missing-feature"
    ]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "same_firm_reports[0].dimension_movement_summary[0] feature_ids must be material to referenced scorecard runs"
    ]


def test_private_publication_bundle_rejects_non_material_report_history_series() -> None:
    fixture = _fixture()
    fixture["same_firm_reports"][0]["feature_history_summaries"][0][
        "time_series_id"
    ] = "missing-series"

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "same_firm_reports[0].feature_history_summaries[0] time_series_ids must be material to referenced scorecard runs"
    ]


def test_private_publication_bundle_rejects_unknown_report_movement_scorecard() -> None:
    fixture = _fixture()
    fixture["same_firm_reports"][0]["dimension_movement_summary"][0][
        "scorecard_run_ids"
    ] = ["missing-scorecard"]

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "same_firm_reports[0].dimension_movement_summary[0] scorecard_run_ids must be included in the report scorecard_run_ids"
    ]


def test_private_publication_bundle_rejects_company_mismatch() -> None:
    fixture = _fixture()
    fixture["research_state_transitions"][0]["company_id"] = "other-company"

    assert validate_private_publication_bundle(fixture, SCHEMA_DIR) == [
        "research_state_transitions[0] company_id must match referenced scorecard run 'scorecard-example-2026-04-25'"
    ]


def test_curated_public_output_validates_private_lineage_and_redaction() -> None:
    for row in _curated_fixture():
        assert validate_curated_public_output(row, _fixture(), SCHEMA_DIR) == []


def test_curated_public_output_rejects_unknown_private_report_reference() -> None:
    curated = _curated_output()
    curated["private_publication_refs"]["same_firm_report_ids"] = ["missing-report"]

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output same_firm_report_ids references unknown same-firm report 'missing-report'"
    ]


def test_curated_public_output_rejects_non_material_lineage() -> None:
    curated = _curated_output()
    curated["lineage_summary"]["material_evidence_ids"] = ["missing-evidence"]

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output lineage_summary.material_evidence_ids must be material to referenced private rows"
    ]


def test_curated_public_output_requires_raw_payload_and_ranking_redactions() -> None:
    curated = _curated_output()
    curated["redaction_summary"]["excluded_detail_categories"] = ["raw_source_payload"]

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output redaction_summary.excluded_detail_categories missing required categories: valuation_or_ranking_claims"
    ]


def test_curated_public_output_rejects_public_valuation_claims() -> None:
    curated = _curated_output()
    curated["summary"] = "The public summary includes a price target."

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output contains forbidden public claim phrase 'price target'"
    ]


def test_curated_public_output_rejects_misstated_dimension() -> None:
    curated = _curated_output()
    curated["dimension_summaries"][0]["dimension"] = "conduct and reliability"

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output dimension_summaries[0] dimension must be present in referenced scorecard runs"
    ]


def test_curated_public_output_rejects_misstated_assessment() -> None:
    curated = _curated_output()
    curated["dimension_summaries"][0]["assessment"] = "strong_negative"

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output dimension_summaries[0] assessment must match referenced scorecard runs"
    ]


def test_curated_public_output_rejects_misstated_state_transition() -> None:
    curated = _curated_output()
    curated["research_state_summary"]["current_research_state"] = "avoid"

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated public output research_state_summary must match a referenced research-state transition"
    ]


def test_curated_public_output_rejects_invalid_analysis_date() -> None:
    curated = _curated_output()
    curated["analysis_date"] = "2026-99-99"

    assert validate_curated_public_output(curated, _fixture(), SCHEMA_DIR) == [
        "curated-public-output.schema.json failed validation: '2026-99-99' is not a 'date'"
    ]


def _fixture() -> dict[str, list[dict[str, Any]]]:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _curated_fixture() -> list[dict[str, Any]]:
    return json.loads(CURATED_FIXTURE_PATH.read_text(encoding="utf-8"))


def _schema(name: str) -> dict[str, Any]:
    return json.loads((SCHEMA_DIR / name).read_text(encoding="utf-8"))


def _curated_output() -> dict[str, Any]:
    return _curated_fixture()[0]
