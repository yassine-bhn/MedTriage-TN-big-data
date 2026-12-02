"""Event contract v1 (frozen M0). JSON-Schema validation + no-PII screening."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema

from . import EVENT_DOCTOR_VALIDATED, EVENT_FUSION_RESULT, SCHEMA_VERSION
from .privacy import assert_no_pii

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas" / "events"

_SCHEMA_FILE = {
    EVENT_FUSION_RESULT: "fusion_result.v1.schema.json",
    EVENT_DOCTOR_VALIDATED: "doctor_validated.v1.schema.json",
}


def _load(name: str) -> dict:
    return json.loads((SCHEMAS_DIR / name).read_text())


def combined_schema(event_type: str) -> dict:
    """Single self-contained schema: envelope + event-specific, no external $refs."""
    envelope = _load("event-envelope.v1.schema.json")
    specific = _load(_SCHEMA_FILE[event_type])
    parts = [envelope]
    for sub in specific.get("allOf", []):
        if "$ref" in sub:
            continue  # envelope already added
        parts.append(sub)
    return {"allOf": parts}


def validate_event(event: dict[str, Any], *, check_pii: bool = True) -> None:
    """Raise jsonschema.ValidationError or ValueError on PII. Return None if ok."""
    if event.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(f"unsupported schema_version {event.get('schema_version')!r}; frozen v1={SCHEMA_VERSION!r}")
    etype = event.get("event_type")
    if etype not in (EVENT_FUSION_RESULT, EVENT_DOCTOR_VALIDATED):
        raise ValueError(f"unknown event_type {etype!r}")
    jsonschema.Draft202012Validator(combined_schema(etype)).validate(event)
    if check_pii:
        assert_no_pii(event)


def is_valid(event: dict[str, Any], *, check_pii: bool = True) -> tuple[bool, list[str]]:
    try:
        validate_event(event, check_pii=check_pii)
        return True, []
    except Exception as e:  # noqa: BLE001
        return False, [str(e)]
