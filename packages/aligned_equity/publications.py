from __future__ import annotations

from pathlib import Path
from typing import Any

import jsonschema

from aligned_equity.research_states import validate_research_state_transition
from aligned_equity.scorecards import validate_scorecard_run
from aligned_equity.validation import load_json, validate_json

REQUIRED_CURATED_REDACTION_CATEGORIES = frozenset(
    {"raw_source_payload", "valuation_or_ranking_claims"}
)
FORBIDDEN_PUBLIC_CLAIM_PHRASES = (
    "price target",
    "fair value estimate",
    "valuation estimate",
    "buy recommendation",
    "sell recommendation",
    "ranked #",
    "top-ranked",
)


def validate_private_publication_bundle(
    payload: dict[str, list[dict[str, Any]]], schema_dir: Path
) -> list[str]:
    """Validate private publication rows and their cross-surface references."""

    errors: list[str] = []
    errors.extend(_validate_expected_surfaces(payload))
    if errors:
        return errors

    errors.extend(_validate_surface_contracts(payload, schema_dir))
    if errors:
        return errors

    scorecards_by_id = _index_by_id(payload["scorecard_runs"], "scorecard_run_id")
    errors.extend(
        _validate_unique_ids(
            "scorecard_runs", payload["scorecard_runs"], "scorecard_run_id"
        )
    )
    errors.extend(
        _validate_unique_ids(
            "same_firm_reports",
            payload["same_firm_reports"],
            "same_firm_report_id",
        )
    )
    errors.extend(
        _validate_unique_ids(
            "lens_outputs",
            payload["lens_outputs"],
            "lens_output_id",
        )
    )
    errors.extend(
        _validate_unique_ids(
            "research_state_transitions",
            payload["research_state_transitions"],
            "transition_id",
        )
    )
    errors.extend(_validate_same_firm_report_references(payload, scorecards_by_id))
    errors.extend(_validate_lens_output_references(payload, scorecards_by_id))
    errors.extend(
        _validate_research_state_transition_references(payload, scorecards_by_id)
    )
    return errors


def validate_curated_public_output(
    payload: dict[str, Any],
    private_publications: dict[str, list[dict[str, Any]]],
    schema_dir: Path,
) -> list[str]:
    """Validate curated public outputs against private publication lineage."""

    errors: list[str] = []
    curated_schema = load_json(schema_dir / "curated-public-output.schema.json")
    try:
        validate_json(payload, curated_schema)
    except jsonschema.ValidationError as exc:
        return [f"curated-public-output.schema.json failed validation: {exc.message}"]

    private_errors = validate_private_publication_bundle(private_publications, schema_dir)
    if private_errors:
        return [f"private publication bundle failed validation: {error}" for error in private_errors]

    scorecards_by_id = _index_by_id(
        private_publications["scorecard_runs"], "scorecard_run_id"
    )
    reports_by_id = _index_by_id(
        private_publications["same_firm_reports"], "same_firm_report_id"
    )
    transitions_by_id = _index_by_id(
        private_publications["research_state_transitions"], "transition_id"
    )

    refs = payload["private_publication_refs"]
    referenced_scorecards = _collect_references(
        errors,
        "scorecard_run_ids",
        refs["scorecard_run_ids"],
        scorecards_by_id,
        "scorecard run",
    )
    referenced_reports = _collect_references(
        errors,
        "same_firm_report_ids",
        refs["same_firm_report_ids"],
        reports_by_id,
        "same-firm report",
    )
    referenced_transitions = _collect_references(
        errors,
        "research_state_transition_ids",
        refs["research_state_transition_ids"],
        transitions_by_id,
        "research-state transition",
    )

    _extend_company_mismatch_errors(
        errors,
        payload["company_id"],
        referenced_scorecards,
        referenced_reports,
        referenced_transitions,
    )
    _extend_curated_lineage_errors(
        errors,
        payload,
        referenced_scorecards,
        referenced_reports,
    )
    _extend_curated_private_claim_errors(
        errors,
        payload,
        referenced_scorecards,
        referenced_reports,
        referenced_transitions,
    )
    _extend_curated_redaction_errors(errors, payload)
    _extend_forbidden_public_claim_errors(errors, payload)
    return errors


def _validate_expected_surfaces(payload: dict[str, list[dict[str, Any]]]) -> list[str]:
    expected_surfaces = {
        "scorecard_runs",
        "same_firm_reports",
        "lens_outputs",
        "research_state_transitions",
    }
    if set(payload) != expected_surfaces:
        return [
            "private publication bundle must contain scorecard_runs, same_firm_reports, lens_outputs, and research_state_transitions"
        ]

    errors: list[str] = []
    for surface in expected_surfaces:
        if not payload[surface]:
            errors.append(f"private publication bundle requires at least one {surface} row")
    return errors


def _validate_surface_contracts(
    payload: dict[str, list[dict[str, Any]]], schema_dir: Path
) -> list[str]:
    errors: list[str] = []
    report_schema = load_json(schema_dir / "same-firm-report.schema.json")
    lens_schema = load_json(schema_dir / "lens-output.schema.json")

    for index, row in enumerate(payload["scorecard_runs"]):
        errors.extend(
            f"scorecard_runs[{index}] {error}"
            for error in validate_scorecard_run(row, schema_dir)
        )

    for index, row in enumerate(payload["same_firm_reports"]):
        try:
            validate_json(row, report_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"same_firm_reports[{index}] schema validation failed: {exc.message}")

    for index, row in enumerate(payload["lens_outputs"]):
        try:
            validate_json(row, lens_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"lens_outputs[{index}] schema validation failed: {exc.message}")

    for index, row in enumerate(payload["research_state_transitions"]):
        errors.extend(
            f"research_state_transitions[{index}] {error}"
            for error in validate_research_state_transition(row, schema_dir)
        )
    return errors


def _validate_unique_ids(
    surface: str, rows: list[dict[str, Any]], id_field: str
) -> list[str]:
    ids = [row[id_field] for row in rows]
    if len(ids) != len(set(ids)):
        return [f"{surface} must not repeat {id_field} values"]
    return []


def _validate_same_firm_report_references(
    payload: dict[str, list[dict[str, Any]]], scorecards_by_id: dict[str, dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    for report_index, report in enumerate(payload["same_firm_reports"]):
        referenced_scorecards: list[dict[str, Any]] = []
        for scorecard_run_id in report["scorecard_run_ids"]:
            scorecard = scorecards_by_id.get(scorecard_run_id)
            if scorecard is None:
                errors.append(
                    f"same_firm_reports[{report_index}] scorecard_run_ids references unknown scorecard run {scorecard_run_id!r}"
                )
                continue
            referenced_scorecards.append(scorecard)
            if report["company_id"] != scorecard["company_id"]:
                errors.append(
                    f"same_firm_reports[{report_index}] company_id must match referenced scorecard run {scorecard_run_id!r}"
                )

        if not referenced_scorecards:
            continue
        material = _material_union(referenced_scorecards)
        _extend_missing_material_errors(
            errors,
            f"same_firm_reports[{report_index}]",
            report,
            material,
            evidence_field="material_evidence_ids",
            feature_field="material_feature_ids",
            time_series_field="time_series_ids",
        )

        report_scorecard_ids = set(report["scorecard_run_ids"])
        for movement_index, movement in enumerate(report["dimension_movement_summary"]):
            unknown_movement_scorecards = set(movement["scorecard_run_ids"]) - report_scorecard_ids
            if unknown_movement_scorecards:
                errors.append(
                    f"same_firm_reports[{report_index}].dimension_movement_summary[{movement_index}] scorecard_run_ids must be included in the report scorecard_run_ids"
                )
            _extend_missing_material_errors(
                errors,
                f"same_firm_reports[{report_index}].dimension_movement_summary[{movement_index}]",
                movement,
                material,
                evidence_field="evidence_ids",
                feature_field="feature_ids",
                time_series_field="time_series_ids",
            )

        for history_index, history in enumerate(report["feature_history_summaries"]):
            _extend_missing_material_errors(
                errors,
                f"same_firm_reports[{report_index}].feature_history_summaries[{history_index}]",
                {
                    "evidence_ids": history["evidence_ids"],
                    "feature_ids": history["feature_ids"],
                    "time_series_ids": [history["time_series_id"]],
                },
                material,
                evidence_field="evidence_ids",
                feature_field="feature_ids",
                time_series_field="time_series_ids",
            )
    return errors


def _validate_lens_output_references(
    payload: dict[str, list[dict[str, Any]]], scorecards_by_id: dict[str, dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    for lens_index, lens_output in enumerate(payload["lens_outputs"]):
        scorecard_run_id = lens_output["scorecard_run_id"]
        scorecard = scorecards_by_id.get(scorecard_run_id)
        if scorecard is None:
            errors.append(
                f"lens_outputs[{lens_index}] scorecard_run_id references unknown scorecard run {scorecard_run_id!r}"
            )
            continue
        if lens_output["company_id"] != scorecard["company_id"]:
            errors.append(
                f"lens_outputs[{lens_index}] company_id must match referenced scorecard run {scorecard_run_id!r}"
            )

        scorecard_dimensions = {
            assessment["dimension"] for assessment in scorecard["dimension_assessments"]
        }
        if set(lens_output["material_scorecard_dimensions"]) - scorecard_dimensions:
            errors.append(
                f"lens_outputs[{lens_index}] material_scorecard_dimensions must be present in the referenced scorecard run"
            )

        _extend_missing_material_errors(
            errors,
            f"lens_outputs[{lens_index}]",
            lens_output,
            _material_union([scorecard]),
            evidence_field="material_evidence_ids",
            feature_field="material_feature_ids",
            time_series_field="time_series_ids",
        )
    return errors


def _validate_research_state_transition_references(
    payload: dict[str, list[dict[str, Any]]], scorecards_by_id: dict[str, dict[str, Any]]
) -> list[str]:
    errors: list[str] = []
    for transition_index, transition in enumerate(payload["research_state_transitions"]):
        scorecard_run_id = transition["scorecard_run_id"]
        scorecard = scorecards_by_id.get(scorecard_run_id)
        if scorecard is None:
            errors.append(
                f"research_state_transitions[{transition_index}] scorecard_run_id references unknown scorecard run {scorecard_run_id!r}"
            )
            continue
        if transition["company_id"] != scorecard["company_id"]:
            errors.append(
                f"research_state_transitions[{transition_index}] company_id must match referenced scorecard run {scorecard_run_id!r}"
            )

        unknown_triggering_evidence = set(transition["triggering_evidence_ids"]) - set(
            scorecard["material_evidence_ids"]
        )
        if unknown_triggering_evidence:
            errors.append(
                f"research_state_transitions[{transition_index}] triggering_evidence_ids must be material to the referenced scorecard run"
            )

        for change_index, change in enumerate(transition["scorecard_dimension_changes"]):
            _extend_missing_material_errors(
                errors,
                f"research_state_transitions[{transition_index}].scorecard_dimension_changes[{change_index}]",
                change,
                _material_union([scorecard]),
                evidence_field="evidence_ids",
                feature_field="feature_ids",
                time_series_field="time_series_ids",
            )
    return errors


def _extend_missing_material_errors(
    errors: list[str],
    prefix: str,
    row: dict[str, Any],
    material: dict[str, set[str]],
    *,
    evidence_field: str,
    feature_field: str,
    time_series_field: str,
) -> None:
    if set(row[evidence_field]) - material["material_evidence_ids"]:
        errors.append(f"{prefix} {evidence_field} must be material to referenced scorecard runs")
    if set(row[feature_field]) - material["material_feature_ids"]:
        errors.append(f"{prefix} {feature_field} must be material to referenced scorecard runs")
    if set(row[time_series_field]) - material["time_series_ids"]:
        errors.append(f"{prefix} {time_series_field} must be material to referenced scorecard runs")


def _collect_references(
    errors: list[str],
    field: str,
    ids: list[str],
    rows_by_id: dict[str, dict[str, Any]],
    label: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row_id in ids:
        row = rows_by_id.get(row_id)
        if row is None:
            errors.append(f"curated public output {field} references unknown {label} {row_id!r}")
            continue
        rows.append(row)
    return rows


def _extend_company_mismatch_errors(
    errors: list[str],
    company_id: str,
    scorecards: list[dict[str, Any]],
    reports: list[dict[str, Any]],
    transitions: list[dict[str, Any]],
) -> None:
    for surface, rows, id_field in (
        ("scorecard run", scorecards, "scorecard_run_id"),
        ("same-firm report", reports, "same_firm_report_id"),
        ("research-state transition", transitions, "transition_id"),
    ):
        for row in rows:
            if row["company_id"] != company_id:
                errors.append(
                    f"curated public output company_id must match referenced {surface} {row[id_field]!r}"
                )


def _extend_curated_lineage_errors(
    errors: list[str],
    payload: dict[str, Any],
    scorecards: list[dict[str, Any]],
    reports: list[dict[str, Any]],
) -> None:
    material = _curated_material_union(scorecards, reports)
    lineage = payload["lineage_summary"]
    for field in (
        "material_evidence_ids",
        "material_feature_ids",
        "time_series_ids",
        "source_ids",
    ):
        if set(lineage[field]) - material[field]:
            errors.append(
                f"curated public output lineage_summary.{field} must be material to referenced private rows"
            )


def _extend_curated_private_claim_errors(
    errors: list[str],
    payload: dict[str, Any],
    scorecards: list[dict[str, Any]],
    reports: list[dict[str, Any]],
    transitions: list[dict[str, Any]],
) -> None:
    scorecard_assessments = {
        assessment["dimension"]: assessment["assessment"]
        for scorecard in scorecards
        for assessment in scorecard["dimension_assessments"]
    }
    report_movements = {
        movement["dimension"]: movement["movement"]
        for report in reports
        for movement in report["dimension_movement_summary"]
    }

    for index, summary in enumerate(payload["dimension_summaries"]):
        dimension = summary["dimension"]
        if dimension not in scorecard_assessments:
            errors.append(
                f"curated public output dimension_summaries[{index}] dimension must be present in referenced scorecard runs"
            )
            continue
        if summary["assessment"] != scorecard_assessments[dimension]:
            errors.append(
                f"curated public output dimension_summaries[{index}] assessment must match referenced scorecard runs"
            )
        if "movement" in summary and dimension in report_movements:
            if summary["movement"] != report_movements[dimension]:
                errors.append(
                    f"curated public output dimension_summaries[{index}] movement must match referenced same-firm reports"
                )

    if "research_state_summary" in payload:
        state_summary = payload["research_state_summary"]
        if not any(
            state_summary["current_research_state"] == transition["current_research_state"]
            and state_summary["proposed_research_state"]
            == transition["proposed_research_state"]
            for transition in transitions
        ):
            errors.append(
                "curated public output research_state_summary must match a referenced research-state transition"
            )


def _extend_curated_redaction_errors(errors: list[str], payload: dict[str, Any]) -> None:
    categories = set(payload["redaction_summary"]["excluded_detail_categories"])
    missing = sorted(REQUIRED_CURATED_REDACTION_CATEGORIES - categories)
    if missing:
        errors.append(
            "curated public output redaction_summary.excluded_detail_categories missing "
            f"required categories: {', '.join(missing)}"
        )


def _extend_forbidden_public_claim_errors(
    errors: list[str], payload: dict[str, Any]
) -> None:
    for text in _iter_strings(payload):
        text_lower = text.lower()
        for phrase in FORBIDDEN_PUBLIC_CLAIM_PHRASES:
            if phrase in text_lower:
                errors.append(
                    f"curated public output contains forbidden public claim phrase {phrase!r}"
                )
                return


def _iter_strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for child in value.values() for text in _iter_strings(child)]
    if isinstance(value, list):
        return [text for child in value for text in _iter_strings(child)]
    return []


def _index_by_id(rows: list[dict[str, Any]], id_field: str) -> dict[str, dict[str, Any]]:
    return {row[id_field]: row for row in rows}


def _material_union(scorecards: list[dict[str, Any]]) -> dict[str, set[str]]:
    return {
        "material_evidence_ids": {
            evidence_id
            for scorecard in scorecards
            for evidence_id in scorecard["material_evidence_ids"]
        },
        "material_feature_ids": {
            feature_id
            for scorecard in scorecards
            for feature_id in scorecard["material_feature_ids"]
        },
        "time_series_ids": {
            time_series_id
            for scorecard in scorecards
            for time_series_id in scorecard["time_series_ids"]
        },
        "source_ids": {
            source_id for scorecard in scorecards for source_id in scorecard["source_ids"]
        },
    }


def _curated_material_union(
    scorecards: list[dict[str, Any]], reports: list[dict[str, Any]]
) -> dict[str, set[str]]:
    return {
        "material_evidence_ids": {
            evidence_id
            for row in (*scorecards, *reports)
            for evidence_id in row["material_evidence_ids"]
        },
        "material_feature_ids": {
            feature_id
            for row in (*scorecards, *reports)
            for feature_id in row["material_feature_ids"]
        },
        "time_series_ids": {
            time_series_id
            for row in (*scorecards, *reports)
            for time_series_id in row["time_series_ids"]
        },
        "source_ids": {
            source_id for row in (*scorecards, *reports) for source_id in row["source_ids"]
        },
    }
