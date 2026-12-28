from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import jsonschema

from aligned_equity.validation import load_json, validate_json

CAUSAL_LANGUAGE_PATTERN = re.compile(
    r"\b(caus(?:e|ed|es|ing|al)|driv(?:e|es|en|ing)|lead(?:s|ing)? to|"
    r"result(?:s|ed|ing)? in|because of)\b",
    re.IGNORECASE,
)

# Decision relevance is about research states, never about how a security will perform.
PERFORMANCE_PROMISE_PATTERN = re.compile(
    r"\b(outperform\w*|underperform\w*|price targets?|target prices?|upside|"
    r"(?:expected|excess|future|guaranteed) returns?|guarantee[sd]?|"
    r"will (?:rise|fall|gain|appreciate|beat))\b",
    re.IGNORECASE,
)
# A disclaimer negates the act of predicting ("does not predict upside"). A negated outcome
# ("will not outperform") is still a performance statement, so plain negation is not enough.
_PREDICTING = (
    r"(?:claim|promis|predict|forecast|estimat|impl|guarante|suggest|assess|measur|"
    r"indicat|expect|calculat|provid|support|offer|mak|state|represent)\w*"
)
_DISCLAIMER_BEFORE = re.compile(
    rf"(?:\b(?:not|never|cannot|nor|without)\b|n't\b)\s+(?:\w+\s+){{0,2}}?{_PREDICTING}|"
    rf"\bno\s+(?:\w+\s+)?{_PREDICTING}",
    re.IGNORECASE,
)
# "no price target" and "not a guarantee" disclaim; "no upside" is itself a prediction.
_DIRECT_NEGATION = re.compile(r"\b(?:no|not)\s+(?:an?\s+|any\s+)?$", re.IGNORECASE)
_NOT_DIRECTLY_NEGATABLE = re.compile(r"(?:out|under)perform|will |upside", re.IGNORECASE)
_DISCLAIMER_AFTER = re.compile(
    rf"\s+(?:is|are|was|were)\s+(?:not|never)\s+(?:\w+\s+)?{_PREDICTING}", re.IGNORECASE
)
_CLAUSE_BREAK = re.compile(r"[.;:!?]|\b(?:but|however|although|because|so|yet)\b", re.IGNORECASE)
# "does not provide X and shows Y": a finite verb after "and" starts a new statement.
_NEW_PREDICATE = re.compile(
    r"\band\s+(?=(?:\w+ly\s+)?(?:shows|has|have|offers|carries|suggests|indicates|presents|"
    r"implies|provides|supports|gives|points|reveals|looks|sees|expects|predicts|is|are|will)\b)",
    re.IGNORECASE,
)
_ASSERTIVE_MATCH = re.compile(r"(?:out|under)perform|will ", re.IGNORECASE)
_ASSERTIVE_TAIL = re.compile(r"\s+(?:is|are|looks?|remains?)\b", re.IGNORECASE)


def validate_decision_output(payload: dict[str, Any], schema_dir: Path) -> list[str]:
    """Validate a decision memo payload against contract and causal-claim guardrails."""

    errors: list[str] = []
    schema = load_json(schema_dir / "decision-output.schema.json")
    try:
        validate_json(payload, schema)
    except jsonschema.ValidationError as exc:
        return [f"decision-output.schema.json failed validation: {exc.message}"]

    errors.extend(_validate_material_evidence_links(payload))
    errors.extend(_validate_causal_language(payload))
    for field_name, text in _decision_text_fields(payload):
        errors.extend(validate_no_performance_promise(field_name, text))
    return errors


def validate_no_performance_promise(field_name: str, text: str) -> list[str]:
    return [
        f"{field_name} makes an investment-performance statement: {match.group(0)!r}"
        for match in PERFORMANCE_PROMISE_PATTERN.finditer(text)
        if not _is_disclaimed(text, match)
    ]


def _is_disclaimed(text: str, match: re.Match[str]) -> bool:
    tail = text[match.end() :]
    if _DISCLAIMER_AFTER.match(tail):
        return True
    clause = _CLAUSE_BREAK.split(text[: match.start()])[-1]
    clause = _NEW_PREDICATE.split(clause)[-1]
    if _ASSERTIVE_MATCH.match(match.group(0)) or _ASSERTIVE_TAIL.match(tail):
        # After a comma, a verb starts a new statement; a noun may continue a list.
        clause = clause.split(",")[-1]
    if _DISCLAIMER_BEFORE.search(clause):
        return True
    return not _NOT_DIRECTLY_NEGATABLE.match(match.group(0)) and bool(
        _DIRECT_NEGATION.search(clause)
    )


def _decision_text_fields(payload: dict[str, Any]) -> list[tuple[str, str]]:
    text_fields = [
        ("likely_action_implication", payload["likely_action_implication"]),
        ("value_of_information_note", payload["value_of_information_note"]),
    ]
    text_fields.extend(
        (f"scorecard_dimension_assessments[{index}].rationale", assessment["rationale"])
        for index, assessment in enumerate(payload["scorecard_dimension_assessments"])
    )
    return text_fields


def _validate_material_evidence_links(payload: dict[str, Any]) -> list[str]:
    material_evidence_ids = set(payload["material_evidence_ids"])
    errors: list[str] = []
    for assessment in payload["scorecard_dimension_assessments"]:
        assessment_evidence = set(assessment["evidence_ids"])
        missing = sorted(assessment_evidence - material_evidence_ids)
        if missing:
            dimension = assessment["dimension"]
            errors.append(
                f"dimension assessment {dimension!r} references evidence outside "
                f"material_evidence_ids: {missing}"
            )
    return errors


def _validate_causal_language(payload: dict[str, Any]) -> list[str]:
    causal_claim = payload["causal_claim"]
    if causal_claim["claim_type"] == "causal_effect" and causal_claim.get("causal_design"):
        return []

    errors: list[str] = []
    for field_name, text in _decision_text_fields(payload):
        if CAUSAL_LANGUAGE_PATTERN.search(text):
            errors.append(
                f"{field_name} uses causal language without causal_effect claim type "
                "and causal_design metadata"
            )
    return errors
