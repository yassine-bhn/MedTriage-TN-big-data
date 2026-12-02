"""SYN-02 — synthetic event stream. Seeded; frozen contract v1; no PII.

Emits `FUSION_RESULT` + `DOCTOR_VALIDATED` (+ corrections). `VALIDATED`
required for retraining pool. `TBD→fill` resolved here with documented
synthetic defaults; not clinically verified; no real patient data.
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from .. import EVENT_DOCTOR_VALIDATED, EVENT_FUSION_RESULT, SCHEMA_VERSION
from ..events import validate_event
from ..privacy import assert_no_pii

SYN02_SCHEMA_ID = "metriage-tn/SYN-02/v1"

_URGENCY = ["EMERGENCY", "URGENT", "ROUTINE"]
_SPECIALTY = ["Gastroenterology", "Cardiology", "Neurology", "General medicine", "Pulmonology"]
_CONDITIONS = ["gastritis", "reflux", "gastroenteritis", "migraine", "viral infection", "pneumonia", "anxiety"]
_SYMPTOMS = ["stomach ache", "headache", "fever", "cough", "chest pain", "fatigue", "nausea"]
_MODEL_VERSIONS = {"imaging": "syn-imaging-0.0.0", "asr": "syn-asr-0.0.0", "triage": "syn-triage-0.0.0"}
PIPELINE_VERSION = "metriage-data-0.1.0"


def _ts(base: datetime, seconds: int) -> str:
    return (base + timedelta(seconds=seconds)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def generate_syn02(n_cases: int = 25, seed: int = 0, validated_fraction: float = 0.8,
                   correction_fraction: float = 0.25) -> list[dict[str, Any]]:
    """Return a list of validated events (FUSION_RESULT then optional DOCTOR_VALIDATED per case)."""
    rng = random.Random(seed)
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    events: list[dict[str, Any]] = []

    def _event(etype: str, case_id: str, subject_id: str, seq: int, **payload: Any) -> dict[str, Any]:
        ev = {
            "schema_version": SCHEMA_VERSION,
            "event_id": str(uuid.UUID(int=rng.getrandbits(128))),
            "event_type": etype,
            "emitted_at": _ts(base, seq),
            "subject_id": subject_id,          # pseudonymous; no PII
            "case_id": case_id,                # opaque; no PII
            "source": "syn-02-generator",
            "model_versions": dict(_MODEL_VERSIONS),
            "pipeline_version": PIPELINE_VERSION,
            "correlation_id": case_id,
        }
        ev.update(payload)
        assert_no_pii(ev)
        validate_event(ev)
        return ev

    for i in range(n_cases):
        case_id = f"syn02-case-{seed}-{i:05d}"
        subject_id = f"syn02-subj-{seed}-{i:05d}"
        seq = i * 10
        urgency = rng.choice(_URGENCY)
        red_flag = urgency == "EMERGENCY"
        specialty = rng.choice(_SPECIALTY)
        conditions = rng.sample(_CONDITIONS, k=rng.randint(1, 3))
        symptoms = rng.sample(_SYMPTOMS, k=rng.randint(1, 3))
        confidence = round(rng.uniform(0.4, 0.95), 3)
        partial = rng.random() < 0.1
        fusion = _event(
            EVENT_FUSION_RESULT, case_id, subject_id, seq,
            urgency=urgency, red_flag=red_flag,
            red_flag_rules_fired=(["SYNTHETIC_RED_FLAG"] if red_flag else []),
            specialty=specialty, possible_conditions=conditions, symptoms=symptoms,
            imaging_findings=[], confidence=confidence, calibration=None, partial=partial,
            emergency=red_flag, emergency_number="190",
            wording="findings for the doctor to review",
        )
        events.append(fusion)

        if rng.random() < validated_fraction:
            corrected = rng.random() < correction_fraction
            final_specialty = specialty if not corrected else rng.choice([s for s in _SPECIALTY if s != specialty])
            final_conditions = conditions if not corrected else rng.sample(_CONDITIONS, k=rng.randint(1, 3))
            corrections = []
            if corrected:
                corrections = [{
                    "field": "specialty", "original": specialty, "corrected": final_specialty,
                    "field2": "possible_conditions", "original2": conditions, "corrected2": final_conditions,
                }]
            original_prediction = {
                "urgency": urgency, "specialty": specialty, "possible_conditions": conditions, "confidence": confidence,
            }
            final_label = {
                "urgency": urgency, "specialty": final_specialty, "possible_conditions": final_conditions,
                "red_flag": red_flag, "label_source": "synthetic-doctor",  # not a real clinician
            }
            validated = _event(
                EVENT_DOCTOR_VALIDATED, case_id, subject_id, seq + 5,
                validated=True, doctor_id=f"syn02-doctor-{seed}-{i % 3}",  # pseudonymous; no name/PII
                original_prediction=original_prediction, final_label=final_label,
                corrections=corrections, signature=None, reviewed_at=_ts(base, seq + 5),
                validation_state="VALIDATED",
            )
            events.append(validated)

    return events
