from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Callable

import pytest
from aligned_equity.claim_trace import freshness_at
from aligned_equity.contracts import SCHEMA_DIR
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
