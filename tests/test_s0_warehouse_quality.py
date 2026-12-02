"""TDD tests for Tasks 3 & 4: warehouse raw->staging->marts + grains + cleaning/quality gates."""

from pathlib import Path
import pytest
import yaml

from metriage_data.governance.warehouse import (
    evaluate_cleaning_batch,
    validate_warehouse_model,
)

BD = Path(__file__).resolve().parent.parent


def test_warehouse_and_quality_artifacts_exist_and_validate():
    model_path = BD / "schemas" / "warehouse" / "warehouse-model.yaml"
    assert model_path.exists()
    assert (BD / "docs" / "warehouse-and-metrics.md").exists()
    assert (BD / "docs" / "cleaning-and-quality-gates.md").exists()

    model = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    validate_warehouse_model(model)


def test_warehouse_rejects_mart_built_on_raw_and_missing_grain():
    model_path = BD / "schemas" / "warehouse" / "warehouse-model.yaml"
    model = yaml.safe_load(model_path.read_text(encoding="utf-8"))

    # Missing grain fails
    bad_grain = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    bad_grain["tables"][0]["grain"] = ""
    with pytest.raises(ValueError, match="grain"):
        validate_warehouse_model(bad_grain)

    # Mart depending directly on raw_* fails
    bad_mart = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    for t in bad_mart["tables"]:
        if t["layer"] == "marts":
            t["depends_on"] = ["raw_events__fusion_result"]
            break
    with pytest.raises(ValueError, match="raw"):
        validate_warehouse_model(bad_mart)

    # Business logic in raw or staging fails
    bad_logic = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    bad_logic["tables"][0]["contains_business_logic"] = True
    with pytest.raises(ValueError, match="business_logic"):
        validate_warehouse_model(bad_logic)


def test_warehouse_rejects_pii_and_silent_verified():
    model_path = BD / "schemas" / "warehouse" / "warehouse-model.yaml"
    bad = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    bad["tables"][0]["columns"].append("patient_id")
    with pytest.raises(ValueError, match="PII"):
        validate_warehouse_model(bad)

    bad_v = yaml.safe_load(model_path.read_text(encoding="utf-8"))
    bad_v["verified"] = True
    with pytest.raises(ValueError, match="verified"):
        validate_warehouse_model(bad_v)


def test_cleaning_gate_dedup_event_time_no_silent_drop_and_loud_fail():
    events = [
        {
            "schema_version": "1.0",
            "event_id": "e1",
            "event_type": "FUSION_RESULT",
            "emitted_at": "2026-12-01T10:00:00Z",
            "ingested_at": "2026-12-01T10:05:00Z",
            "subject_id": "subj-1",
            "case_id": "case-1",
            "source": "outbox",
            "model_versions": {"imaging": "unregistered"},
            "pipeline_version": "0.1.0",
            "urgency": "ROUTINE",
            "red_flag": False,
            "confidence": 0.8,
            "partial": False,
        },
        # duplicate event_id (late arrival)
        {
            "schema_version": "1.0",
            "event_id": "e1",
            "event_type": "FUSION_RESULT",
            "emitted_at": "2026-12-01T10:00:00Z",
            "ingested_at": "2026-12-01T10:15:00Z",
            "subject_id": "subj-1",
            "case_id": "case-1",
            "source": "outbox",
            "model_versions": {"imaging": "unregistered"},
            "pipeline_version": "0.1.0",
            "urgency": "ROUTINE",
            "red_flag": False,
            "confidence": 0.8,
            "partial": False,
        },
        # out-of-order earlier event_time
        {
            "schema_version": "1.0",
            "event_id": "e0",
            "event_type": "FUSION_RESULT",
            "emitted_at": "2026-12-01T09:00:00Z",
            "ingested_at": "2026-12-01T10:20:00Z",
            "subject_id": "subj-2",
            "case_id": "case-2",
            "source": "outbox",
            "model_versions": {"imaging": "unregistered"},
            "pipeline_version": "0.1.0",
            "urgency": "EMERGENCY",
            "red_flag": True,
            "confidence": 0.99,
            "partial": False,
            "emergency": True,
            "emergency_number": "190",
        },
        # invalid PII row -> must go to rejected (no silent drop), fingerprint only
        {
            "schema_version": "1.0",
            "event_id": "e-bad",
            "event_type": "FUSION_RESULT",
            "emitted_at": "2026-12-01T10:00:00Z",
            "subject_id": "subj-3",
            "case_id": "case-3",
            "source": "outbox",
            "model_versions": {},
            "pipeline_version": "0.1.0",
            "patient_name": "Should Reject",
            "urgency": "ROUTINE",
            "red_flag": False,
            "confidence": 0.5,
            "partial": False,
        },
    ]

    res = evaluate_cleaning_batch(events, fail_on_rejected=False)
    # 2 unique valid events sorted by event_time (e0 before e1), 1 duplicate, 1 rejected
    assert [r["event_id"] for r in res["kept"]] == ["e0", "e1"]
    assert res["duplicates"] == 1
    assert len(res["rejected"]) == 1
    assert "row_fingerprint" in res["rejected"][0]
    assert "Should Reject" not in str(res["rejected"][0])
    # Reconciliation: input == kept + duplicates + rejected
    assert res["reconciled"] is True
    assert len(events) == len(res["kept"]) + res["duplicates"] + len(res["rejected"])

    # Loud failure when fail_on_rejected=True
    with pytest.raises(ValueError, match="quality gate"):
        evaluate_cleaning_batch(events, fail_on_rejected=True)
