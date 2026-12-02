"""Professional naming & non-diagnostic wording checks for frozen event contract v1."""

from __future__ import annotations

import re
from typing import Any, Iterable

from ..privacy import iter_strings

_SNAKE_RE = re.compile(r"^[a-z][a-z0-9_]*$")

# Synonyms / camelCase variants forbidden in machine contracts (`01-decisions` + S0 strategy).
FORBIDDEN_SYNONYMS = frozenset({
    "patient_id",
    "user_id",
    "member_id",
    "review_state",
    "approval_state",
    "modelVersion",
    "schemaVersion",
    "eventType",
    "subjectId",
    "caseId",
    "doctorId",
    "eventId",
    "pipelineVersion",
    "modelVersions",
})

# Frozen terms that must never be silently renamed.
FROZEN_NAMES = frozenset({
    "schema_version",
    "1.0",
    "FUSION_RESULT",
    "DOCTOR_VALIDATED",
    "subject_id",
    "case_id",
    "source",
    "model_versions",
    "pipeline_version",
    "correlation_id",
    "imaging",
    "EMERGENCY",
    "URGENT",
    "ROUTINE",
    "UNKNOWN",
    "DOCTOR_REVIEW",
    "VALIDATED",
    "SAMU 190",
    "SYN-01",
    "SYN-02",
    "ADR-0005",
})

_DIAGNOSIS_PATTERNS = (
    re.compile(r"\byou\s+have\b", re.IGNORECASE),
    re.compile(r"\bdiagnosis\s*:", re.IGNORECASE),
    re.compile(r"\bdiagnosed\s+with\b", re.IGNORECASE),
)


def is_snake_case(name: str) -> bool:
    """Return True iff `name` is lower snake_case."""
    return bool(_SNAKE_RE.match(name))


def assert_no_synonyms(keys: Iterable[str]) -> None:
    """Raise ValueError if any key violates snake_case or uses a forbidden synonym."""
    bad: list[str] = []
    for k in keys:
        if k in FORBIDDEN_SYNONYMS or not is_snake_case(k):
            bad.append(k)
    if bad:
        raise ValueError(f"forbidden naming/synonym keys: {bad}")


def assert_safe_wording(text: str) -> None:
    """Reject direct diagnosis wording; MedTriage-TN is not a medical device."""
    for pat in _DIAGNOSIS_PATTERNS:
        if pat.search(text):
            raise ValueError(f"unsafe diagnostic wording matched {pat.pattern!r}")


def _collect_keys(obj: Any) -> list[str]:
    keys: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.append(str(k))
            # model_versions maps slot names (which may vary until G0) to version strings; skip dynamic value keys only if needed
            if k != "model_versions":
                keys.extend(_collect_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.extend(_collect_keys(item))
    return keys


def validate_naming_surface(payload: dict[str, Any]) -> None:
    """Validate snake_case keys, absence of synonyms, and safe non-diagnostic wording."""
    assert_no_synonyms(_collect_keys(payload))
    for path, val in iter_strings(payload):
        try:
            assert_safe_wording(val)
        except ValueError as e:
            raise ValueError(f"{e} at {path!r}") from e
