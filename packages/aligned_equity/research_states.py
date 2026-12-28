from __future__ import annotations

from pathlib import Path
from typing import Any, Final

import jsonschema

from aligned_equity.validation import load_json, validate_json

ALLOWED_RESEARCH_STATE_TRANSITIONS: Final[dict[str, tuple[str, ...]]] = {
    "watch": (
        "long_term_candidate",
        "dislocation_candidate",
        "thesis_weakened",
        "deteriorating",
        "avoid",
    ),
    "long_term_candidate": (
        "thesis_strengthened",
        "thesis_weakened",
        "watch",
        "deteriorating",
        "avoid",
    ),
    "dislocation_candidate": (
        "thesis_strengthened",
        "thesis_weakened",
        "watch",
        "deteriorating",
        "avoid",
    ),
    "thesis_strengthened": (
        "long_term_candidate",
        "watch",
        "thesis_weakened",
        "deteriorating",
    ),
    "thesis_weakened": (
        "watch",
        "deteriorating",
        "avoid",
        "thesis_strengthened",
    ),
    "deteriorating": ("watch", "avoid", "thesis_weakened"),
    "avoid": ("watch",),
}


def validate_research_state_transition(
    payload: dict[str, Any], schema_dir: Path
) -> list[str]:
    """Validate research-state transitions beyond JSON Schema shape checks."""

    schema = load_json(schema_dir / "research-state-transition.schema.json")
    try:
        validate_json(payload, schema)
    except jsonschema.ValidationError as exc:
        return [f"research-state-transition.schema.json failed validation: {exc.message}"]

    current_state = payload["current_research_state"]
    proposed_state = payload["proposed_research_state"]
    allowed_next_states = ALLOWED_RESEARCH_STATE_TRANSITIONS[current_state]
    if proposed_state not in allowed_next_states:
        return [
            f"research-state transition from {current_state!r} to {proposed_state!r} is not allowed"
        ]
    return []
