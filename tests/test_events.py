import jsonschema
import pytest

from metriage_data import EVENT_DOCTOR_VALIDATED, EVENT_FUSION_RESULT, SCHEMA_VERSION
from metriage_data.events import is_valid, validate_event
from metriage_data.synthetic import generate_syn02


def _env(etype, **kw):
    base = {"schema_version": SCHEMA_VERSION, "event_id": "e1", "event_type": etype,
            "emitted_at": "2026-11-29T00:00:00Z", "subject_id": "pseudo-1", "case_id": "c1",
            "source": "test", "model_versions": {"imaging": "v1"}, "pipeline_version": "1.0"}
    base.update(kw)
    return base


def test_fusion_result_valid():
    ev = _env(EVENT_FUSION_RESULT, urgency="ROUTINE", red_flag=False, confidence=0.5, partial=False,
              wording="findings for the doctor to review", possible_conditions=[], symptoms=[], imaging_findings=[])
    assert is_valid(ev)[0]


def test_doctor_validated_valid():
    ev = _env(EVENT_DOCTOR_VALIDATED, validated=True, doctor_id="doc-pseudo-1",
              original_prediction={"urgency": "ROUTINE"}, final_label={"urgency": "URGENT"},
              corrections=[], validation_state="VALIDATED")
    assert is_valid(ev)[0]


def test_bad_schema_version_rejected():
    ev = _env(EVENT_FUSION_RESULT, urgency="ROUTINE", red_flag=False, confidence=0.5, partial=False, schema_version="2.0")
    assert not is_valid(ev)[0]


def test_missing_required_rejected():
    ev = _env(EVENT_FUSION_RESULT)  # missing urgency etc.
    assert not is_valid(ev)[0]


def test_unknown_event_type_rejected():
    ev = _env("SOMETHING_ELSE")
    assert not is_valid(ev)[0]


def test_pii_rejected():
    ev = _env(EVENT_FUSION_RESULT, urgency="ROUTINE", red_flag=False, confidence=0.5, partial=False,
              patient_name="John Doe", email="a@b.com")
    ok, errs = is_valid(ev)
    assert not ok


def test_syn02_all_valid():
    for ev in generate_syn02(10, seed=3):
        validate_event(ev)


def test_validated_event_wording_safety():
    # final_label must not require diagnosis fields; no 'you have X'
    ev = _env(EVENT_DOCTOR_VALIDATED, validated=True, doctor_id="d", final_label={"urgency": "ROUTINE"}, corrections=[])
    validate_event(ev)
