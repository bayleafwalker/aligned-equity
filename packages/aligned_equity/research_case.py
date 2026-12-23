from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

from aligned_equity.claim_trace import (
    feature_label,
    find_case,
    freshness_at,
    freshness_label,
    provenance_label,
    render_decision_claims,
    render_review,
    rights_label,
    validate_attribution,
    validate_captures,
    validate_case_language,
    validate_decision_claims,
    validate_evidence_matches_source,
    validate_observed,
    validate_review,
    validate_review_against_prior,
)
from aligned_equity.evidence import build_decision_output, validate_evidence_record
from aligned_equity.features import validate_feature_record
from aligned_equity.identifiers import validate_entity_identifier_record
from aligned_equity.source_ledger import (
    validate_decision_readiness,
    validate_source_ledger_record,
)
from aligned_equity.validation import SCHEMA_DIR

_DECISION_PARAMETER_FIELDS = (
    "analysis_date",
    "decision_context",
    "current_research_state",
    "dimension",
    "assessment",
    "rationale",
    "likely_action_implication",
    "value_of_information_assessment",
    "value_of_information_note",
)
_CASE_STRING_FIELDS = (
    "case_id",
    "status",
    "predeclared_at",
    "predeclared_question",
    "scope",
    "decision_impact_status",
)


def _validate_case_shape(bundle: Any) -> list[str]:
    """Guard every field consumed by the joiner and Markdown renderer."""

    if not isinstance(bundle, dict):
        return ["research case bundle must be an object"]
    errors: list[str] = []
    case = bundle.get("case")
    if not isinstance(case, dict):
        return ["case must be an object"]
    for field in _CASE_STRING_FIELDS:
        if not isinstance(case.get(field), str) or not case[field].strip():
            errors.append(f"case.{field} must be a non-empty string")
    observations = case.get("observations")
    if not isinstance(observations, list):
        errors.append("case.observations must be an array")
    else:
        for index, observation in enumerate(observations):
            if not isinstance(observation, dict):
                errors.append(f"case.observations[{index}] must be an object")
                continue
            for field in ("evidence_id", "source_section", "statement"):
                if not isinstance(observation.get(field), str) or not observation[field].strip():
                    errors.append(
                        f"case.observations[{index}].{field} must be a non-empty string"
                    )
    gaps = case.get("gaps")
    if not isinstance(gaps, list) or any(not isinstance(gap, str) for gap in gaps):
        errors.append("case.gaps must be an array of strings")
    amendments = case.get("amendments", [])
    if not isinstance(amendments, list) or any(not isinstance(item, str) for item in amendments):
        errors.append("case.amendments must be an array of strings when present")
    if "data_attribution" in case and not isinstance(case["data_attribution"], str):
        errors.append("case.data_attribution must be a string when present")

    parameters = case.get("decision_parameters")
    if not isinstance(parameters, dict):
        errors.append("case.decision_parameters must be an object")
    else:
        missing = [field for field in _DECISION_PARAMETER_FIELDS if field not in parameters]
        extras = sorted(set(parameters) - set(_DECISION_PARAMETER_FIELDS) - {"causal_claim"})
        if missing:
            errors.append(f"case.decision_parameters missing fields: {', '.join(missing)}")
        if extras:
            errors.append(f"case.decision_parameters has unsupported fields: {', '.join(extras)}")
        for field in _DECISION_PARAMETER_FIELDS:
            if field in parameters and not isinstance(parameters[field], str):
                errors.append(f"case.decision_parameters.{field} must be a string")
        if "causal_claim" in parameters and not isinstance(parameters["causal_claim"], dict):
            errors.append("case.decision_parameters.causal_claim must be an object")

    if not isinstance(bundle.get("company"), dict):
        errors.append("company must be an object")
    for field in ("source_ledger_records", "evidence_records", "feature_records"):
        records = bundle.get(field)
        if not isinstance(records, list):
            errors.append(f"{field} must be an array")
            continue
        if field != "feature_records" and not records:
            errors.append(f"case requires at least one {field.replace('_records', '').replace('_', '-')} record")
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                errors.append(f"{field}[{index}] must be an object")
    return errors


def build_research_case_packet(
    bundle: dict[str, Any], schema_dir: Path = SCHEMA_DIR, capture_dir: Path | None = None
) -> tuple[dict[str, Any], list[str]]:
    """Validate and join a bounded research case using the existing contracts.

    ``capture_dir`` is the directory of the case file; ``raw_capture_path`` is relative to it.
    A reviewed prior case is looked up there, then in the repository's ``cases`` directories.
    """

    errors = _validate_case_shape(bundle)
    if errors:
        return {}, errors
    case = bundle.get("case", {})
    company = bundle.get("company", {})
    sources = bundle.get("source_ledger_records", [])
    evidence = bundle.get("evidence_records", [])
    features = bundle.get("feature_records", [])
    errors = []

    if not case.get("case_id") or not case.get("predeclared_question"):
        errors.append("case requires case_id and predeclared_question")
    if not isinstance(sources, list) or not sources:
        errors.append("case requires at least one source-ledger record")
    if not isinstance(evidence, list) or not evidence:
        errors.append("case requires at least one evidence record")
    if not isinstance(features, list):
        errors.append("feature_records must be an array")
    if errors:
        return {}, errors

    errors.extend(validate_entity_identifier_record(company, schema_dir))
    for source in sources:
        if not source.get("reuse_posture") or not source.get("reuse_posture_notes"):
            errors.append(
                f"source_id {source.get('source_id', '[unknown]')} requires an explicit "
                "reuse_posture and reuse_posture_notes for a research case"
            )
        if (
            source.get("reuse_posture") == "reproduction-authorized"
            and not source.get("reuse_license_locator")
        ):
            errors.append(
                f"source_id {source.get('source_id', '[unknown]')} has reproduction-authorized "
                "reuse_posture without reuse_license_locator"
            )
        errors.extend(validate_source_ledger_record(source, schema_dir))
    for record in evidence:
        errors.extend(validate_evidence_record(record, schema_dir))
    for feature in features:
        errors.extend(validate_feature_record(feature, schema_dir))
    if errors:
        return {}, errors
    errors.extend(validate_attribution(case, sources))
    errors.extend(validate_evidence_matches_source(evidence, sources))
    errors.extend(validate_case_language(case))

    source_ids = {record["source_id"] for record in sources}
    evidence_by_id = {record["evidence_id"]: record for record in evidence}
    if len(source_ids) != len(sources):
        errors.append("source-ledger source_id values must be unique within a case")
    if len(evidence_by_id) != len(evidence):
        errors.append("evidence_id values must be unique within a case")

    for record in evidence:
        if record["company_id"] != company.get("company_id"):
            errors.append(
                f"evidence {record['evidence_id']} company_id does not match case company"
            )
    try:
        analysis_date = date.fromisoformat(case["decision_parameters"]["analysis_date"])
    except ValueError:
        return {}, [*errors, "case.decision_parameters.analysis_date must be an ISO date"]
    errors.extend(
        validate_decision_readiness(
            evidence_records=evidence,
            # Gate on freshness at the decision date, not on the status typed at collection.
            source_ledger_records=[
                {**source, "freshness_status": freshness_at(source, analysis_date)[0]}
                for source in sources
            ],
            value_of_information_assessment=case.get("decision_parameters", {}).get(
                "value_of_information_assessment", ""
            ),
            schema_dir=schema_dir,
        )
    )

    feature_ids: set[str] = set()
    for feature in features:
        feature_id = feature["feature_id"]
        if feature_id in feature_ids:
            errors.append(f"feature_id {feature_id} is duplicated")
        feature_ids.add(feature_id)
        if feature["company_id"] != company.get("company_id"):
            errors.append(f"feature {feature_id} company_id does not match case company")
        unknown_evidence = set(feature["source_evidence_ids"]) - set(evidence_by_id)
        if unknown_evidence:
            errors.append(f"feature {feature_id} references unknown evidence: {sorted(unknown_evidence)}")
        unknown_sources = set(feature["source_ids"]) - source_ids
        if unknown_sources:
            errors.append(f"feature {feature_id} references unknown sources: {sorted(unknown_sources)}")
        expected_sources = {
            evidence_by_id[evidence_id]["source_id"]
            for evidence_id in feature["source_evidence_ids"]
            if evidence_id in evidence_by_id
        }
        if not expected_sources.issubset(set(feature["source_ids"])):
            errors.append(f"feature {feature_id} omits a source linked by its evidence")

    observations = case.get("observations", [])
    for observation in observations:
        if observation.get("evidence_id") not in evidence_by_id:
            errors.append(
                f"case observation references unknown evidence_id "
                f"{observation.get('evidence_id', '[missing]')}"
            )
    claim_errors = validate_decision_claims(case, set(evidence_by_id))
    claim_errors.extend(validate_review(case, set(evidence_by_id)))
    errors.extend(claim_errors)
    prior = None
    if not claim_errors:
        errors.extend(validate_observed(case, features))
        if case.get("review"):
            directories = [capture_dir] if capture_dir else []
            directories += sorted((schema_dir.parent / "cases").glob("*/"))
            prior = find_case(case["review"]["prior_case_id"], directories)
            if prior is not None:
                prior_errors = _validate_case_shape(prior)
                errors.extend(f"prior case: {error}" for error in prior_errors)
                if not prior_errors:
                    errors.extend(validate_review_against_prior(case, prior))
    errors.extend(validate_captures(case, evidence, sources, features, capture_dir))
    if errors:
        return {}, errors

    parameters = case.get("decision_parameters", {})
    decision, decision_errors = build_decision_output(
        evidence_records=evidence,
        source_ledger_records=sources,
        schema_dir=schema_dir,
        **parameters,
    )
    if decision_errors:
        return {}, decision_errors
    return {
        "case": case,
        "company": company,
        "source_ledger_records": sources,
        "evidence_records": evidence,
        "feature_records": features,
        "decision_output": decision,
        "prior_case_found": prior is not None,
    }, []


def render_research_case_markdown(packet: dict[str, Any], as_of: date | None = None) -> str:
    """Render a validated packet with source lineage and limits visible at ``as_of``."""

    as_of = as_of or date.today()
    case = packet["case"]
    company = packet["company"]
    sources = {source["source_id"]: source for source in packet["source_ledger_records"]}
    evidence = {record["evidence_id"]: record for record in packet["evidence_records"]}
    decision = packet["decision_output"]

    lines = [
        f"# {company['display_name']}: {case['case_id']}",
        "",
        f"**Case status:** {case['status']}",
        f"**Analysis date:** {decision['analysis_date']}; **source freshness judged at:** {as_of}",
        f"**Question (predeclared {case['predeclared_at']}):** {case['predeclared_question']}",
        "",
        case["scope"],
        "",
        "## Sources",
        "",
        "| Source | Provenance | Observed | Freshness | Readiness | Reuse posture |",
        "|---|---|---|---|---|---|",
    ]
    for source in packet["source_ledger_records"]:
        lines.append(
            f"| [{source['source_name']}]({source['source_locator']}) "
            f"(`{source['source_id']}`) | {provenance_label(source)} | {source['observed_at']} | "
            f"{freshness_label(source, as_of)} | "
            f"{source['extraction_readiness']} | {rights_label(source)} |"
        )
    lines.extend(["", "Source reuse notes: "])
    lines.extend(f"- `{source['source_id']}`: {source['reuse_posture_notes']}" for source in sources.values())
    if case.get("data_attribution"):
        lines.extend(["", f"**Attribution:** {case['data_attribution']}"])

    for amendment in case.get("amendments", []):
        lines.extend(["", f"**Amended:** {amendment}"])

    lines.extend(["", "## Source observations", ""])
    for observation in case.get("observations", []):
        record = evidence[observation["evidence_id"]]
        source = sources[record["source_id"]]
        lines.extend(
            [
                f"### {record['evidence_id']}",
                "",
                f"**Source section:** {observation['source_section']}  ",
                f"**Source:** [{source['source_name']}]({source['source_locator']})  ",
                f"**Provenance:** {provenance_label(source)}  ",
                f"**Confidence:** source {record['source_confidence']}; extraction "
                f"{record['extraction_confidence']}; interpretation {record['interpretation_confidence']}",
                "",
                observation["statement"],
                "",
                *(
                    f"- Captured field `{field['pointer']}`: `{field['value']}`"
                    for field in observation.get("source_fields", [])
                ),
                "",
                f"Limit: {record['confidence_notes']}",
                "",
            ]
        )

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for feature in packet["feature_records"]:
        grouped[feature["feature_key"]].append(feature)
    lines.extend(["## Normalized features", ""])
    for feature_key, observations in sorted(grouped.items()):
        ordered = sorted(
            observations,
            key=lambda item: item.get("period_start")
            or item.get("effective_date")
            or item["observed_at"],
        )
        unit = ordered[0].get("feature_unit", "")
        lines.extend(
            [
                f"### `{feature_key}` ({unit})",
                "",
                "| Observation | Value | Source status | Scope | Comparability |",
                "|---|---:|---|---|---|",
            ]
        )
        for feature in ordered:
            period = feature.get("period_start", feature.get("effective_date", feature["observed_at"]))
            lines.append(
                f"| {period} | {feature['feature_value']} | {feature_label(feature, sources)} | "
                f"{feature['accounting_scope']} | {feature['same_firm_comparable']} |"
            )
        lines.extend(["", ordered[0]["comparability_notes"], ""])

    lines.extend(["## Decision view", ""])
    lines.extend(
        [
            f"- **Context:** {decision['decision_context']}",
            f"- **Research state:** {decision['current_research_state']}",
            f"- **Assessment:** {decision['scorecard_dimension_assessments'][0]['assessment']}",
            f"- **Value of information:** {decision['value_of_information_assessment']}",
            f"- **Decision impact:** {case['decision_impact_status']}",
            "",
            "### Claims and their sources",
            "",
            *render_decision_claims(packet, as_of),
            "### Decision relevance",
            "",
            *render_review(packet),
            "",
            "### Open evidence gaps",
            "",
        ]
    )
    lines.extend(f"- {gap}" for gap in case.get("gaps", []))
    lines.extend(
        [
            "",
            "This view is an internal research example. It is not a personalized "
            "recommendation, does not authorize a trade, and does not claim that any "
            "decision changed or that evidence caused an outcome.",
            "",
        ]
    )
    return "\n".join(lines)
