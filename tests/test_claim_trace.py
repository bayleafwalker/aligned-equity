from __future__ import annotations

import copy
import json
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Callable

import pytest
from aligned_equity.claim_trace import freshness_at
from aligned_equity.contracts import SCHEMA_DIR
from aligned_equity.decision_output import validate_no_performance_promise
from aligned_equity.research_case import build_research_case_packet, render_research_case_markdown

from apps.research_case import main

CASE_DIR = Path(__file__).resolve().parents[1] / "cases/finland"
PRIOR = CASE_DIR / "nokia-prh-issuer-record-2026-10-17.json"
REVIEW = CASE_DIR / "nokia-prh-issuer-review-2026-12-23.json"
CAPTURE = "captures/prh-ytj-0112038-9-2026-12-23.json"
REVIEW_DAY = date(2026, 12, 23)


def _load(path: Path = REVIEW) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _errors(bundle: dict[str, Any], capture_dir: Path | None = CASE_DIR) -> list[str]:
    packet, errors = build_research_case_packet(bundle, SCHEMA_DIR, capture_dir)
    assert bool(errors) == (packet == {})
    return errors


def _render(bundle: dict[str, Any], as_of: date = REVIEW_DAY) -> str:
    packet, errors = build_research_case_packet(bundle, SCHEMA_DIR, CASE_DIR)
    assert errors == []
    return render_research_case_markdown(packet, as_of)


def _claim_section(markdown: str, heading: str) -> str:
    return markdown.split(f"#### {heading} (interpretation)")[1].split("\n###")[0]


def test_reader_can_go_from_decision_claim_to_captured_source_value() -> None:
    markdown = _render(_load())
    claim = _claim_section(markdown, "Rationale")

    assert "https://avoindata.prh.fi/opendata-ytj-api/v3/companies?businessId=0112038-9" in claim
    assert f"capture `{CAPTURE}`" in claim and "verified" in claim
    assert "Rights: reproduction authorized under https://creativecommons.org/licenses/by/4.0/" in claim
    assert "Freshness: current" in claim
    assert "**Uncertainty:**" in claim
    assert "(#nokia-prh-main-business-line-2026-12-23)" in claim
    assert "### nokia-prh-main-business-line-2026-12-23\n" in markdown
    assert "- Captured field `/companies/0/mainBusinessLine/type`: `70100`" in markdown


def test_claim_without_evidence_is_shown_as_unsourced() -> None:
    claim = _claim_section(_render(_load()), "Value of information")

    assert "NO SOURCE" in claim
    assert "Rests on observation" not in claim


def test_recorded_current_source_is_shown_stale_when_read_later() -> None:
    markdown = _render(_load(PRIOR))

    assert "STALE (checked 2026-10-17, 67 days before 2026-12-23" in markdown
    assert "Freshness: current" not in markdown
    assert "capture NOT HELD" in _claim_section(markdown, "Rationale")
    assert "decision relevance NOT MEASURED" in markdown


@pytest.mark.parametrize(
    ("recorded", "frequency", "checked", "expected"),
    [
        ("current", "daily", "2026-12-23", "current"),
        ("current", "daily", "2026-12-22", "stale"),
        ("current", "annual", "2026-01-01", "current"),
        ("current", "annual", "2025-12-01", "stale"),
        ("current", "event-driven", "2026-12-22", "unknown"),
        ("current", "unknown", "2026-12-22", "unknown"),
        ("current", "daily", "2026-12-24", "unknown"),
        ("current", "daily", "last autumn", "unknown"),
        ("stale", "daily", "2026-12-23", "stale"),
        ("unknown", "one-off", "2026-12-23", "unknown"),
    ],
)
def test_freshness_never_improves_on_the_record(
    recorded: str, frequency: str, checked: str, expected: str
) -> None:
    source = {
        "freshness_status": recorded,
        "expected_update_frequency": frequency,
        "freshness_as_of": checked,
    }
    assert freshness_at(source, REVIEW_DAY)[0] == expected


def test_out_of_date_source_cannot_support_a_more_research_is_pointless_decision() -> None:
    bundle = _load(PRIOR)
    parameters = bundle["case"]["decision_parameters"]
    parameters["value_of_information_assessment"] = "more_research_unlikely_to_change_action"
    assert _errors(bundle) == []

    parameters["analysis_date"] = "2026-12-23"
    assert any("uses stale source_id" in error for error in _errors(bundle))


@pytest.mark.parametrize(
    ("posture", "label"),
    [("link-only", "NOT CLEARED for reproduction"), ("unknown", "RIGHTS UNRESOLVED")],
)
def test_unlicensed_source_is_labelled_and_cannot_hold_a_capture(posture: str, label: str) -> None:
    bundle = _load(PRIOR)
    bundle["source_ledger_records"][0]["reuse_posture"] = posture
    assert label in _claim_section(_render(bundle), "Rationale")

    bundle = _load()
    bundle["source_ledger_records"][0]["reuse_posture"] = posture
    assert any("holds a capture without reproduction authority" in e for e in _errors(bundle))


def test_fixture_is_never_presented_as_real_evidence() -> None:
    bundle = _load()
    bundle["source_ledger_records"][0]["retrieval_method"] = "fixture"

    assert "FIXTURE: not real company evidence" in _claim_section(_render(bundle), "Rationale")


def test_altered_missing_or_escaping_capture_is_rejected(tmp_path: Path) -> None:
    case_dir = tmp_path / "case"
    shutil.copytree(CASE_DIR, case_dir)
    assert _errors(_load(), case_dir) == []

    escaping = _load()
    shutil.copy(CASE_DIR / CAPTURE, tmp_path / "outside.json")
    escaping["source_ledger_records"][0]["raw_capture_path"] = "../outside.json"
    assert any("capture is missing" in error for error in _errors(escaping, case_dir))

    with (case_dir / CAPTURE).open("a") as capture:
        capture.write(" ")
    assert any("does not match raw_hash" in error for error in _errors(_load(), case_dir))

    (case_dir / CAPTURE).unlink()
    assert any("capture is missing" in error for error in _errors(_load(), case_dir))
    assert any("cannot be checked" in error for error in _errors(_load(), None))


def _set_field(**change: Any) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["observations"][1]["source_fields"][0].update(change)


def _set_claim(**change: Any) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["decision_claims"][0].update(change)


def _set_review(**change: Any) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["review"].update(change)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (_set_field(value="62010"), "is '70100' in the capture, not '62010'"),
        (_set_field(pointer="/companies/0/revenue"), "is not in the capture"),
        (lambda case: case["observations"][1].pop("source_fields"), "must quote source_fields"),
        (lambda case: case.pop("decision_claims"), "decision_claims must be an array"),
        (lambda case: case["decision_claims"].pop(0), "must trace decision field rationale"),
        (_set_claim(evidence_ids=["invented"]), "references unknown evidence_id invented"),
        (_set_claim(uncertainty=" "), "uncertainty must be a non-empty string"),
        (_set_claim(uncertainty="Little: the shares have upside."), "investment-performance"),
        (_set_review(outcome="changed_research_state"), "does not agree"),
        (_set_review(prior_research_state="avoid"), "does not agree"),
        (_set_review(reviewer_kind="user"), "reviewer_kind must be one of"),
        (_set_review(rechecks=[]), "rechecks must be a non-empty array"),
        (_set_review(finding="Expected returns improved."), "investment-performance"),
        (
            lambda case: case["decision_parameters"].update(rationale="Nokia will outperform."),
            "investment-performance",
        ),
    ],
)
def test_untraceable_or_overclaiming_case_is_rejected(
    mutate: Callable[[dict[str, Any]], Any], message: str
) -> None:
    bundle = _load()
    mutate(bundle["case"])

    assert any(message in error for error in _errors(bundle))


def test_review_measures_research_state_against_the_actual_prior_case() -> None:
    prior, current = _load(PRIOR), _load()
    review = current["case"]["review"]
    assert review["prior_case_id"] == prior["case"]["case_id"]
    assert review["prior_analysis_date"] == prior["case"]["decision_parameters"]["analysis_date"]
    assert review["prior_research_state"] == prior["case"]["decision_parameters"]["current_research_state"]
    before = {item["evidence_id"]: item["statement"] for item in prior["case"]["observations"]}
    after = {item["evidence_id"]: item["statement"] for item in current["case"]["observations"]}
    assert {item["prior_evidence_id"] for item in review["rechecks"]} == set(before)
    for item in review["rechecks"]:
        assert item["result"] == "unchanged"
        assert before[item["prior_evidence_id"]] == after[item["evidence_id"]]

    markdown = _render(current)
    assert "watch before, watch after" in markdown
    assert "relevance to a person's decision is NOT MEASURED" in markdown


def test_cli_renders_the_review_at_a_chosen_date(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([str(REVIEW), "--as-of", "2027-01-23"]) == 0
    assert "STALE (checked 2026-12-23, 31 days before 2027-01-23" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("field", "value"),
    [("source_locator", "https://example.org/other"), ("raw_hash", "0" * 64)],
)
@pytest.mark.parametrize("path", [PRIOR, REVIEW])
def test_evidence_may_not_name_a_different_source_than_the_ledger(
    path: Path, field: str, value: str
) -> None:
    bundle = _load(path)
    bundle["evidence_records"][0][field] = value

    assert any(f"{field} does not match source_id" in error for error in _errors(bundle))


def test_links_use_the_source_records_own_locator() -> None:
    packet, errors = build_research_case_packet(_load(), SCHEMA_DIR, CASE_DIR)
    assert errors == []
    packet = copy.deepcopy(packet)
    for record in packet["evidence_records"]:
        record["source_locator"] = "https://example.org/other"

    assert "example.org" not in render_research_case_markdown(packet, REVIEW_DAY)


def test_fixture_is_labelled_in_source_and_feature_rows() -> None:
    bundle = _load()
    bundle["source_ledger_records"][0]["retrieval_method"] = "fixture"
    markdown = _render(bundle)
    source_row = next(line for line in markdown.splitlines() if line.startswith("| [PRH"))
    feature_row = next(line for line in markdown.splitlines() if "| 70100 |" in line)
    assert "FIXTURE: not real company evidence" in source_row
    assert "current" not in source_row
    assert "FIXTURE: not real company evidence" in feature_row


def test_fixture_is_labelled_without_observations_claims_or_features() -> None:
    bundle = _load(PRIOR)
    bundle["source_ledger_records"][0]["retrieval_method"] = "fixture"
    bundle["feature_records"] = []
    bundle["case"]["observations"] = []
    for claim in bundle["case"]["decision_claims"]:
        claim["evidence_ids"] = []

    assert "FIXTURE: not real company evidence" in _render(bundle)


@pytest.mark.parametrize("path", [PRIOR, REVIEW])
def test_every_cited_evidence_id_needs_one_observation(path: Path) -> None:
    bundle = _load(path)
    observations = bundle["case"]["observations"]
    removed = observations.pop(0)
    errors = _errors(bundle)
    assert any(
        f"decision claim rationale cites evidence {removed['evidence_id']}" in error
        for error in errors
    )

    observations[:] = [removed]
    assert any("feature " in e and "has no observation" in e for e in _errors(bundle))

    observations.append(removed)
    assert any("has more than one observation" in error for error in _errors(bundle))


def test_feature_value_is_checked_against_the_capture() -> None:
    bundle = _load()
    bundle["feature_records"][0]["feature_value"] = "62010"
    assert any("is '70100' in the capture, not '62010'" in error for error in _errors(bundle))

    bundle = _load()
    bundle["case"]["observations"][1]["source_fields"][0].pop("feature_id")
    assert any("needs exactly one quoted field" in error for error in _errors(bundle))

    bundle["feature_records"][0]["extraction_method"] = "manual_coding"
    assert "derived value NOT CHECKED against the capture" in _render(bundle)


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (
            lambda review: review["rechecks"][0].update(prior_evidence_id="invented"),
            "invented is not in the prior case",
        ),
        (_set_review(prior_analysis_date="2026-10-16"), "prior_analysis_date does not match"),
        (_set_review(prior_analysis_date="last autumn"), "must be an ISO date"),
        (_set_review(prior_analysis_date="2027-01-01"), "is after this case's analysis_date"),
        (_set_review(outcome="exposed_evidence_gap"), "needs a gap the prior case did not list"),
        (
            _set_review(prior_case_id="nokia-prh-issuer-source-adequacy-review-2026-12-23"),
            "must name a different case",
        ),
    ],
)
def test_review_must_agree_with_the_prior_case(
    mutate: Callable[[dict[str, Any]], Any], message: str
) -> None:
    bundle = _load()
    takes_review = message == "invented is not in the prior case"
    mutate(bundle["case"]["review"] if takes_review else bundle["case"])

    assert any(message in error for error in _errors(bundle))


def test_review_of_a_case_that_is_not_in_the_repository_says_so() -> None:
    bundle = _load()
    assert "Prior case NOT FOUND" not in _render(bundle)

    bundle["case"]["review"]["prior_case_id"] = "elsewhere"
    assert "Prior case NOT FOUND" in _render(bundle)


def test_nul_in_capture_path_is_a_validation_error() -> None:
    bundle = _load()
    bundle["source_ledger_records"][0]["raw_capture_path"] = "captures/a\0b.json"

    assert any("prh-ytj-nokia" in error and "capture" in error for error in _errors(bundle))


@pytest.mark.parametrize(
    "mutate",
    [
        lambda case: case.update(scope="Nokia will outperform."),
        lambda case: case["gaps"].append("The upside is not yet priced in."),
        lambda case: case.update(decision_impact_status="Guaranteed returns."),
        lambda case: case["observations"][0].update(statement="Shares will rise."),
    ],
)
def test_performance_check_covers_all_case_prose(mutate: Callable[[dict[str, Any]], Any]) -> None:
    bundle = _load()
    mutate(bundle["case"])

    assert any("investment-performance" in error for error in _errors(bundle))


@pytest.mark.parametrize(
    "text",
    [
        "This view does not predict upside, expected returns, or a price target.",
        "It makes no claim that the shares will rise.",
        "This is not a guarantee of future returns.",
        "No price target is given.",
        "Future returns are not assessed.",
        "The record cannot support any statement about expected returns.",
    ],
)
def test_honest_performance_disclaimers_are_accepted(text: str) -> None:
    assert validate_no_performance_promise("text", text) == []


@pytest.mark.parametrize(
    "text",
    [
        "Nokia will not outperform.",
        "There is no upside.",
        "There is no doubt the shares will rise.",
        "This does not predict revenue, but upside is likely.",
        "This does not predict revenue, and Nokia will outperform.",
        "We do not predict upside. Expected returns are high.",
    ],
)
def test_negation_elsewhere_does_not_excuse_a_performance_statement(text: str) -> None:
    assert validate_no_performance_promise("text", text) != []


@pytest.mark.parametrize("locator", [" ", "CC BY 4.0", "https://", "ftp://example.org/licence"])
def test_licence_locator_must_be_a_web_url(locator: str) -> None:
    bundle = _load()
    bundle["source_ledger_records"][0]["reuse_license_locator"] = locator

    assert any("reuse_license_locator must be a web URL" in e for e in _errors(bundle))


@pytest.mark.parametrize("attribution", ["", " ", "Data: PRH, CC BY 4.0."])
def test_attribution_must_include_the_licence_url(attribution: str) -> None:
    bundle = _load()
    bundle["case"]["data_attribution"] = attribution

    assert any("data_attribution must include the licence URL" in e for e in _errors(bundle))


def test_name_type_not_in_the_capture_is_not_asserted() -> None:
    for path in (PRIOR, REVIEW):
        bundle = _load(path)
        bundle["case"].pop("amendments", None)
        assert "parallel name" not in json.dumps(bundle)


GOVERNANCE = CASE_DIR / "nokia-prh-governance-register-review-2026-12-26.json"


def test_governance_register_case_quotes_the_held_response() -> None:
    markdown = _render(_load(GOVERNANCE), date(2026, 12, 26))

    assert "`/publicNotices/" in markdown
    assert "2026/178844" in markdown
    assert "unchanged 2, changed 0" in markdown


@pytest.mark.parametrize(
    ("index", "result"), [(0, "changed"), (1, "unchanged")], ids=["claimed-change", "reworded"]
)
def test_recheck_result_must_match_the_comparison(index: int, result: str) -> None:
    bundle = _load(GOVERNANCE)
    bundle["case"]["review"]["rechecks"][index]["result"] = result
    if result == "unchanged":
        bundle["case"]["observations"][index]["statement"] = "A different statement."

    assert any("but compares" in error for error in _errors(bundle))


@pytest.mark.parametrize(
    "text",
    [
        "This does not provide governance data and shows large upside.",
        "The record does not measure pay and offers upside.",
    ],
)
def test_disclaimer_does_not_cover_a_following_predicate(text: str) -> None:
    assert validate_no_performance_promise("text", text) != []


def test_amendments_are_checked_for_performance_statements() -> None:
    bundle = _load()
    bundle["case"]["amendments"] = ["Upside added."]

    assert any("case.amendments[0]" in error for error in _errors(bundle))


@pytest.mark.parametrize(
    ("feature_id", "observation", "message"),
    [
        ("nokia-prh-no-such-feature", 1, "unknown feature_id"),
        (None, 0, "observation it cites"),
    ],
)
def test_misplaced_feature_id_is_rejected(
    feature_id: str | None, observation: int, message: str
) -> None:
    bundle = _load()
    known = bundle["feature_records"][0]["feature_id"]
    bundle["case"]["observations"][observation]["source_fields"][1]["feature_id"] = feature_id or known

    assert any(message in error for error in _errors(bundle))


def test_attribution_must_name_the_publisher() -> None:
    bundle = _load()
    bundle["case"]["data_attribution"] = "License: https://creativecommons.org/licenses/by/4.0/."

    assert any("must name the source" in error for error in _errors(bundle))
