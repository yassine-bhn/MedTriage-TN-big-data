"""TDD tests for Tasks 5 & 6: Development handoff + all-model readiness & no-promotion checks."""

import json
from pathlib import Path
import pytest

from metriage_data.governance.models import (
    DEFAULT_PROPOSED_SLOTS,
    FIXED_SLOTS,
    REQUIRED_MODEL_REGISTRY_FIELDS,
    validate_model_readiness_entry,
    validate_s0_registry_state,
)

BD = Path(__file__).resolve().parent.parent


def _valid_candidate_model_entry(**overrides):
    entry = {
        "slot": "imaging",
        "model_name": "TBD",
        "model_version": "TBD",
        "lane_and_agent": "vision-lane/ml-builder",
        "source_url_or_commit": "TBD",
        "licence": "blocked",
        "licence_attribution": "TBD",
        "gated": True,
        "gated_request_date": "TBD",
        "gated_status": "blocked",
        "base_weights": "TBD",
        "training_data_ids": ["TBD"],
        "training_data_version_or_hash": "TBD",
        "dataset_card_path": "TBD",
        "split_protocol": "patient/source/cluster frozen split; never random image-level on near-dups",
        "leakage_log": "docs/leakage-log.md",
        "training_command": "TBD",
        "training_config": {},
        "seed": 7,
        "hardware": "TBD",
        "session": "TBD",
        "environment": "TBD",
        "pipeline_version": "0.1.0",
        "model_versions": {},
        "metrics_with_95ci": {"under_triage_rate_ci95": [0.0, 0.0], "red_flag_recall_ci95": [0.0, 0.0]},
        "calibration": {"ece": None},
        "safety_metrics_under_triage_rate": None,
        "safety_metrics_red_flag_recall": None,
        "safety_non_regression": False,
        "export_onnx": True,
        "onnx_opset": "TBD",
        "onnx_size": "TBD",
        "cpu_latency": "TBD",
        "known_limitations": "Trained on public 2D slices from a few sources; not clinically validated.",
        "intended_use": "findings for the doctor to review; not a medical device",
        "out_of_scope_use": "diagnosis; clinical deployment; real patient data",
        "model_card_path": "models/model-cards/TBD.md",
        "status": "candidate",
        "reviewed_by": "pending",
        "clinical_signoff": False,
        "legal_licence_signoff": False,
        "owner": "unknown",
        "contact": "unknown",
        "version_date": "2026-12-01",
        "proposal_vs_verified": "proposal",
        "needs_human": True,
        "no_real_patient_data": True,
        "no_pii": True,
        "sprint": "S0",
    }
    entry.update(overrides)
    return entry


def test_handoff_and_model_readiness_docs_exist():
    handoff = BD / "docs" / "development-handoff.md"
    readiness = BD / "docs" / "model-readiness-checklist.md"
    assert handoff.exists()
    assert readiness.exists()
    assert "outbox" in handoff.read_text(encoding="utf-8").lower()
    assert "CQRS" in handoff.read_text(encoding="utf-8")
    assert "imaging" in readiness.read_text(encoding="utf-8")
    assert "ADR-0005" in readiness.read_text(encoding="utf-8")


def test_s0_registry_remains_unpromoted_and_empty_slots():
    reg = json.loads((BD / "models" / "registry" / "model_versions.json").read_text(encoding="utf-8"))
    promo_lines = [
        line for line in (BD / "models" / "registry" / "promotions.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    validate_s0_registry_state(reg, promo_lines)


def test_slot_invariants_and_required_fields():
    assert "imaging" in FIXED_SLOTS
    assert "fusion" not in FIXED_SLOTS
    assert "fusion" not in DEFAULT_PROPOSED_SLOTS

    validate_model_readiness_entry(_valid_candidate_model_entry(), for_promotion=False)

    for field in REQUIRED_MODEL_REGISTRY_FIELDS:
        bad = _valid_candidate_model_entry()
        bad.pop(field)
        with pytest.raises(ValueError, match=field):
            validate_model_readiness_entry(bad, for_promotion=False)


def test_promotion_blocked_in_s0_and_blocks_tbd_default_or_missing_human_gates():
    # Promotion outside Sprint 6 blocked
    with pytest.raises(ValueError, match="Sprint 6"):
        validate_model_readiness_entry(_valid_candidate_model_entry(sprint="S0", status="champion"), for_promotion=True)

    # Promotion with TBD/DEFAULT or missing clinical/legal/owner blocked even in S6
    with pytest.raises(ValueError, match="TBD|DEFAULT|human|safety"):
        validate_model_readiness_entry(_valid_candidate_model_entry(sprint="S6", status="champion"), for_promotion=True)

    # Non-fixed slot with non-TBD name must be explicitly marked DEFAULT/proposal unless G0 frozen
    with pytest.raises(ValueError, match="G0|DEFAULT"):
        validate_model_readiness_entry(
            _valid_candidate_model_entry(slot="asr", slot_status="frozen"),
            for_promotion=False,
        )
