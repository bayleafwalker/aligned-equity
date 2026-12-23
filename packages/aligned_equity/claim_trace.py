"""Trace decision-view claims to their sources and restate source limits at reading time."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

from aligned_equity.decision_output import validate_no_performance_promise

# The statements of the decision view that are interpretation, not observation.
DECISION_CLAIM_FIELDS = {
    "rationale": "Rationale",
    "likely_action_implication": "Implication",
    "value_of_information_note": "Value of information",
}
REVIEW_OUTCOMES = ("changed_research_state", "preserved_non_decision", "exposed_evidence_gap")
REVIEWER_KINDS = ("agent", "operator")

# Days after which a newer version of the source is expected to exist.
_UPDATE_INTERVAL_DAYS = {"daily": 1, "quarterly": 92, "annual": 366}


def freshness_at(source: dict[str, Any], as_of: date) -> tuple[str, str]:
    """Return (status, reason) at ``as_of``; never better than the recorded status."""

    recorded = source["freshness_status"]
    if recorded != "current":
        return recorded, f"recorded as {recorded} on {source['freshness_as_of']}"
    try:
        checked = date.fromisoformat(source["freshness_as_of"][:10])
    except ValueError:
        return "unknown", f"unreadable freshness date {source['freshness_as_of']!r}"
    age = (as_of - checked).days
    if age < 0:
        return "unknown", f"checked {checked}, after the view date {as_of}"
    frequency = source["expected_update_frequency"]
    reason = f"checked {checked}, {age} days before {as_of}; source updates: {frequency}"
    if age == 0 or frequency == "one-off":
        return "current", reason
    interval = _UPDATE_INTERVAL_DAYS.get(frequency)
    if interval is None:
        return "unknown", reason
    return ("current" if age < interval else "stale"), reason


def freshness_label(source: dict[str, Any], as_of: date) -> str:
    status, reason = freshness_at(source, as_of)
    return f"{status if status == 'current' else status.upper()} ({reason})"


def rights_label(source: dict[str, Any]) -> str:
    posture = source["reuse_posture"]
    if posture == "reproduction-authorized":
        return f"reproduction authorized under {source['reuse_license_locator']}"
    if posture == "link-only":
        return "NOT CLEARED for reproduction: link only"
    return "RIGHTS UNRESOLVED: do not reproduce"


def provenance_label(source: dict[str, Any]) -> str:
    if source["retrieval_method"] == "fixture":
        return "FIXTURE: not real company evidence"
    if source.get("raw_capture_path"):
        return f"capture `{source['raw_capture_path']}`, SHA-256 `{source['raw_hash']}` verified"
    if source.get("raw_hash"):
        return f"capture NOT HELD; recorded SHA-256 `{source['raw_hash']}` cannot be checked here"
    return "capture NOT HELD and no hash recorded"


def validate_decision_claims(case: dict[str, Any], evidence_ids: set[str]) -> list[str]:
    """Require every interpretive statement to name its evidence, or to admit it has none."""

    claims = case.get("decision_claims")
    if not isinstance(claims, list) or any(not isinstance(claim, dict) for claim in claims):
        return ["case.decision_claims must be an array of objects"]
    errors: list[str] = []
    fields = [claim.get("decision_field") for claim in claims]
    for field in DECISION_CLAIM_FIELDS:
        if fields.count(field) != 1:
            errors.append(f"case.decision_claims must trace decision field {field} exactly once")
    for index, claim in enumerate(claims):
        name = f"case.decision_claims[{index}]"
        if claim.get("decision_field") not in tuple(DECISION_CLAIM_FIELDS):
            errors.append(f"{name}.decision_field is not a decision-view statement")
        uncertainty = claim.get("uncertainty")
        if not isinstance(uncertainty, str) or not uncertainty.strip():
            errors.append(f"{name}.uncertainty must be a non-empty string")
        else:
            errors.extend(validate_no_performance_promise(f"{name}.uncertainty", uncertainty))
        linked = claim.get("evidence_ids")
        if not isinstance(linked, list) or any(not isinstance(item, str) for item in linked):
            errors.append(f"{name}.evidence_ids must be an array of strings")
            continue
        for evidence_id in linked:
            if evidence_id not in evidence_ids:
                errors.append(f"{name} references unknown evidence_id {evidence_id}")
    return errors


def validate_review(case: dict[str, Any], evidence_ids: set[str]) -> list[str]:
    """Check an optional follow-up review; its outcome must agree with the research states."""

    review = case.get("review")
    if review is None:
        return []
    if not isinstance(review, dict):
        return ["case.review must be an object"]
    errors: list[str] = []
    for field in ("prior_case_id", "prior_analysis_date", "prior_research_state", "finding"):
        if not isinstance(review.get(field), str) or not review[field].strip():
            errors.append(f"case.review.{field} must be a non-empty string")
    if review.get("reviewer_kind") not in REVIEWER_KINDS:
        errors.append(f"case.review.reviewer_kind must be one of {REVIEWER_KINDS}")
    if review.get("outcome") not in REVIEW_OUTCOMES:
        errors.append(f"case.review.outcome must be one of {REVIEW_OUTCOMES}")
    rechecks = review.get("rechecks")
    if (
        not isinstance(rechecks, list)
        or not rechecks
        or any(not isinstance(item, dict) for item in rechecks)
    ):
        errors.append("case.review.rechecks must be a non-empty array of objects")
        rechecks = []
    for item in rechecks:
        if item.get("evidence_id") not in tuple(evidence_ids):
            errors.append(
                f"case.review.rechecks references unknown evidence_id {item.get('evidence_id')}"
            )
        if not item.get("prior_evidence_id") or item.get("result") not in ("unchanged", "changed"):
            errors.append("case.review.rechecks need prior_evidence_id and an unchanged/changed result")
    if errors:
        return errors
    errors.extend(validate_no_performance_promise("case.review.finding", review["finding"]))
    changed = review["prior_research_state"] != case["decision_parameters"]["current_research_state"]
    if changed != (review["outcome"] == "changed_research_state"):
        errors.append("case.review.outcome does not agree with the prior and current research state")
    return errors


def validate_captures(
    case: dict[str, Any],
    evidence: list[dict[str, Any]],
    sources: list[dict[str, Any]],
    capture_dir: Path | None,
) -> list[str]:
    """Check held captures by hash, and each observation's quoted fields against them."""

    errors: list[str] = []
    captures: dict[str, Any] = {}
    for source in sources:
        relative = source.get("raw_capture_path")
        if not relative:
            continue
        source_id = source["source_id"]
        if source["reuse_posture"] != "reproduction-authorized":
            errors.append(f"source_id {source_id} holds a capture without reproduction authority")
            continue
        if capture_dir is None:
            errors.append(f"source_id {source_id} capture cannot be checked without capture_dir")
            continue
        path = (capture_dir / relative).resolve()
        if not path.is_relative_to(capture_dir.resolve()) or not path.is_file():
            errors.append(f"source_id {source_id} capture is missing: {relative}")
            continue
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != source.get("raw_hash"):
            errors.append(f"source_id {source_id} capture does not match raw_hash")
            continue
        try:
            captures[source_id] = json.loads(content)
        except ValueError:
            errors.append(f"source_id {source_id} capture is not readable JSON")
    source_by_evidence = {record["evidence_id"]: record["source_id"] for record in evidence}
    for observation in case["observations"]:
        evidence_id = observation["evidence_id"]
        source_id = source_by_evidence.get(evidence_id, "")
        fields = observation.get("source_fields", [])
        if not isinstance(fields, list) or any(
            not isinstance(field, dict) or not isinstance(field.get("pointer"), str) or "value" not in field
            for field in fields
        ):
            errors.append(f"observation {evidence_id} source_fields need pointer and value")
            continue
        if source_id not in captures:
            if fields:
                errors.append(f"observation {evidence_id} quotes source_fields without a verified capture")
            continue
        if not fields:
            errors.append(f"observation {evidence_id} must quote source_fields from its capture")
        for field in fields:
            try:
                actual = _resolve_pointer(captures[source_id], field["pointer"])
            except (KeyError, IndexError, ValueError, TypeError):
                errors.append(f"observation {evidence_id}: {field['pointer']} is not in the capture")
                continue
            if actual != field["value"]:
                errors.append(
                    f"observation {evidence_id}: {field['pointer']} is {actual!r} in the capture, "
                    f"not {field['value']!r}"
                )
    return errors


def _resolve_pointer(document: Any, pointer: str) -> Any:
    for part in pointer.lstrip("/").split("/"):
        document = document[int(part)] if isinstance(document, list) else document[part]
    return document


def render_decision_claims(packet: dict[str, Any], as_of: date) -> list[str]:
    """Render each interpretive statement with a direct route to every source behind it."""

    decision = packet["decision_output"]
    text = {
        "rationale": decision["scorecard_dimension_assessments"][0]["rationale"],
        "likely_action_implication": decision["likely_action_implication"],
        "value_of_information_note": decision["value_of_information_note"],
    }
    evidence = {record["evidence_id"]: record for record in packet["evidence_records"]}
    sources = {source["source_id"]: source for source in packet["source_ledger_records"]}
    lines: list[str] = []
    for claim in packet["case"]["decision_claims"]:
        field = claim["decision_field"]
        lines.extend(
            [
                f"#### {DECISION_CLAIM_FIELDS[field]} (interpretation)",
                "",
                text[field],
                "",
                f"- **Uncertainty:** {claim['uncertainty']}",
            ]
        )
        if not claim["evidence_ids"]:
            lines.append("- **NO SOURCE:** analyst judgement, not supported by evidence in this case")
        for evidence_id in claim["evidence_ids"]:
            record = evidence[evidence_id]
            source = sources[record["source_id"]]
            lines.extend(
                [
                    f"- **Rests on observation** [`{evidence_id}`](#{evidence_id})",
                    f"  - Source: [{source['source_name']}]({record['source_locator']}), "
                    f"{source['publisher']}, collected {source['collected_at']}",
                    f"  - Provenance: {provenance_label(source)}",
                    f"  - Rights: {rights_label(source)}",
                    f"  - Freshness: {freshness_label(source, as_of)}",
                    f"  - Confidence: source {record['source_confidence']}, extraction "
                    f"{record['extraction_confidence']}, interpretation {record['interpretation_confidence']}",
                ]
            )
        lines.append("")
    return lines


def render_review(packet: dict[str, Any]) -> list[str]:
    """Render decision relevance as a research-state comparison, nothing more."""

    review = packet["case"].get("review")
    if review is None:
        return ["- **Follow-up review:** none recorded; decision relevance NOT MEASURED"]
    results = [item["result"] for item in review["rechecks"]]
    current_state = packet["decision_output"]["current_research_state"]
    lines = [
        f"- **Follow-up review of:** `{review['prior_case_id']}` ({review['prior_analysis_date']})",
        f"- **Research state:** {review['prior_research_state']} before, {current_state} after",
        f"- **Observations rechecked:** {len(results)}; unchanged {results.count('unchanged')}, "
        f"changed {results.count('changed')}",
        f"- **Outcome:** {review['outcome']}",
        f"- **Finding:** {review['finding']}",
    ]
    if review["reviewer_kind"] == "agent":
        lines.append(
            "- **Reviewer:** agent. This measures the example's research state only; "
            "relevance to a person's decision is NOT MEASURED"
        )
    else:
        lines.append("- **Reviewer:** operator")
    return lines
