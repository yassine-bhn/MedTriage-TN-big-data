"""TDD tests for Task 1: professional naming + frozen event contract v1 inventory."""

from pathlib import Path
import pytest

from metriage_data import EVENT_DOCTOR_VALIDATED, EVENT_FUSION_RESULT, SCHEMA_VERSION
from metriage_data.events import is_valid, validate_event
from metriage_data.governance.naming import (
    FROZEN_NAMES,
    assert_no_synonyms,
    assert_safe_wording,
    is_snake_case,
    validate_naming_surface,
)

BD = Path(__file__).resolve().parent.parent


def _base_env(event_type: str, **overrides):
    ev = {
        "schema_version": SCHEMA_VERSION,
        "event_id": "evt-001",
        "event_type": event_type,
        "emitted_at": "2026-12-01T12:00:00Z",
        "subject_id": "subj-pseudo-001",
        "case_id": "case-pseudo-001",
        "source": "orchestrator_outbox",
        "model_versions": {"imaging": "unregistered-stub"},
        "pipeline_version": "0.1.0",
        "correlation_id": "corr-001",
    }
    ev.update(overrides)
    return ev


def test_naming_doc_exists_and_keeps_frozen_terms():
    doc = BD / "docs" / "event-contract-and-naming.md"
    assert doc.exists()
    text = doc.read_text(encoding="utf-8")
    for token in ("schema_version", "FUSION_RESULT", "DOCTOR_VALIDATED", "SAMU 190", "DOCTOR_REVIEW", "VALIDATED", "subject_id", "case_id", "doctor_id"):
        assert token in text


def test_snake_case_and_no_synonyms():
    assert is_snake_case("subject_id")
    assert not is_snake_case("modelVersion")
    assert not is_snake_case("SubjectId")

    assert_no_synonyms(["subject_id", "case_id", "doctor_id", "model_version", "schema_version", "event_type"])
    for bad in ("patient_id", "user_id", "member_id", "modelVersion", "schemaVersion", "eventType"):
        with pytest.raises(ValueError):
            assert_no_synonyms([bad])


def test_frozen_names_and_event_contract_invariants():
    assert "imaging" in FROZEN_NAMES
    assert "SAMU 190" in FROZEN_NAMES
    # Valid FUSION_RESULT with SAMU 190 emergency
    ev = _base_env(
        EVENT_FUSION_RESULT,
        urgency="EMERGENCY",
        red_flag=True,
        red_flag_rules_fired=["rf_chest_pain_red_flag"],
        confidence=0.92,
        partial=False,
        emergency=True,
        emergency_number="190",
        wording="possible causes to discuss with a doctor",
        possible_conditions=["acute coronary presentation (possible cause to discuss with a doctor)"],
    )
    validate_event(ev)
    validate_naming_surface(ev)

    # Valid DOCTOR_VALIDATED (DOCTOR_REVIEW -> VALIDATED)
    dv = _base_env(
        EVENT_DOCTOR_VALIDATED,
        validated=True,
        doctor_id="doc-pseudo-01",
        validation_state="VALIDATED",
        final_label={"urgency": "URGENT", "red_flag": False},
        corrections=[],
    )
    validate_event(dv)
    validate_naming_surface(dv)

    # Non-VALIDATED doctor event must fail
    bad_dv = _base_env(
        EVENT_DOCTOR_VALIDATED,
        validated=True,
        doctor_id="doc-pseudo-01",
        validation_state="DOCTOR_REVIEW",
        final_label={"urgency": "URGENT"},
    )
    assert not is_valid(bad_dv)[0]


def test_safe_wording_rejects_diagnosis_claims():
    assert_safe_wording("possible causes to discuss with a doctor")
    assert_safe_wording("findings for the doctor to review")
    with pytest.raises(ValueError):
        assert_safe_wording("You have pneumonia.")
    with pytest.raises(ValueError):
        assert_safe_wording("Diagnosis: acute bronchitis")
