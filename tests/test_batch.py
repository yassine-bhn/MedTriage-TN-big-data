from metriage_data.batch import (
    canonical, clean, dataset_version, frozen_split, leakage_and_dedup,
    validated_to_training_rows, verify_no_split_leakage,
)


def _v(event_id, subject_id, urgency="ROUTINE", specialty="General medicine", corrected=False, source="syn"):
    return {"event_id": event_id, "case_id": event_id + "-c", "subject_id": subject_id, "emitted_at": "2026-01-01T00:00:00Z",
            "validated": True, "validation_state": "VALIDATED", "doctor_id": "doc-pseudo",
            "original_prediction": {"urgency": urgency, "specialty": specialty},
            "final_label": {"urgency": urgency, "specialty": specialty, "red_flag": urgency == "EMERGENCY"},
            "corrections": ([{"field": "specialty"}] if corrected else []), "model_versions": {}, "pipeline_version": "1.0",
            "source": source}


def test_validated_to_training_rows():
    rows = validated_to_training_rows([_v("e1", "s1", corrected=True), {"event_type": "FUSION_RESULT", "event_id": "x"}])
    assert len(rows) == 1
    r = rows[0]
    assert r["was_corrected"] and r["split_key"] == "s1" and r["synthetic"] and r["no_real_patient_data"]
    assert r["label"]["urgency"] == "ROUTINE"


def test_only_validated_kept():
    rows = validated_to_training_rows([_v("e1", "s1"), {**_v("e2", "s2"), "validated": False, "validation_state": "DOCTOR_REVIEW"}])
    assert len(rows) == 1


def test_clean_strips_pii_rejects():
    kept, rejected = clean([{"a": 1}, {"email": "x@y.com"}])
    assert len(kept) == 1 and len(rejected) == 1


def test_exact_duplicates_removed_and_logged():
    base = [_v("e1", "s1"), _v("e2", "s2")]
    rows = validated_to_training_rows(base)
    rows.append(dict(rows[0]))  # exact dup
    deduped, rep = leakage_and_dedup(rows)
    assert len(deduped) == len(rows) - 1
    assert rep.exact_duplicates
    assert any(c["check"] == "exact_duplicates" for c in rep.checks)


def test_leakage_checks_one_row_per_check():
    rows = validated_to_training_rows([_v(f"e{i}", f"s{i % 3}") for i in range(20)])
    _, rep = leakage_and_dedup(rows)
    names = {c["check"] for c in rep.checks}
    assert {"exact_duplicates", "near_duplicates", "split_protocol", "source_confounding", "test_not_used_to_choose_model"} <= names
    assert rep.test_used_to_choose_model is False


def test_frozen_split_no_key_spans_splits():
    rows = validated_to_training_rows([_v(f"e{i}", f"subj{i % 5}") for i in range(50)])
    for r in rows:
        r["split_key"] = r["subject_id"]
    split = frozen_split(rows, split_key_field="split_key", seed=3)
    assert set(split) == {"train", "validation", "test"}
    assert verify_no_split_leakage(split, split_key_field="split_key") == []
    # deterministic
    assert frozen_split(rows, split_key_field="split_key", seed=3) == split
    # never random per-row: same key -> same split
    keys = {}
    for s, rs in split.items():
        for r in rs:
            keys.setdefault(r["split_key"], s)
    assert len(keys) == len({r["split_key"] for r in rows})


def test_dataset_version_reproducible():
    rows = validated_to_training_rows([_v("e1", "s1"), _v("e2", "s2")])
    assert dataset_version(rows) == dataset_version(list(reversed(rows)))


def test_validated_to_training_rows_parses_json_strings_from_parquet():
    row = _v("e1", "s1", corrected=False)
    # Simulate ParquetWarehouse._jsonify string serialization
    row["corrections"] = "[]"
    row["final_label"] = '{"urgency":"ROUTINE","red_flag":false}'
    row["original_prediction"] = '{"urgency":"ROUTINE"}'
    row["model_versions"] = '{"imaging":"v1"}'
    out = validated_to_training_rows([row])
    assert len(out) == 1
    assert out[0]["was_corrected"] is False
    assert out[0]["corrections"] == []
    assert out[0]["label"] == {"urgency": "ROUTINE", "red_flag": False}
    assert out[0]["model_versions"] == {"imaging": "v1"}
