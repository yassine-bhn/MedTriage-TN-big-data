"""TDD tests for Task 2: synthetic-only dataset governance + SYN-01/SYN-02 registry."""

from pathlib import Path
import pytest

from metriage_data.governance.datasets import (
    REQUIRED_DATASET_FIELDS,
    validate_dataset_entry,
)

BD = Path(__file__).resolve().parent.parent


def _valid_syn_entry(**overrides):
    entry = {
        "dataset_id": "SYN-01",
        "dataset_name": "synthetic_triage_cases_v1",
        "dataset_version": "v1-seeded",
        "data_owner": "unknown",
        "licence": "Apache-2.0",
        "licence_attribution": "MedTriage-TN synthetic generator (repo Apache-2.0; needs-human confirmation)",
        "provenance": "self-generated via metriage_data.synthetic.syn01 with explicit seed",
        "status": "candidate",
        "data_classification": "synthetic",
        "no_real_patient_data": True,
        "no_pii": True,
        "split_protocol": "frozen patient/source/cluster split; never random per-row",
        "leakage_log": "docs/leakage-log.md",
        "needs_human": True,
        "verified": False,
        "dataset_card_path": "docs/dataset-cards/SYN-01.md",
    }
    entry.update(overrides)
    return entry


def test_dataset_registry_template_and_schema_exist():
    assert (BD / "docs" / "dataset-registry-template.md").exists()
    assert (BD / "schemas" / "synthetic" / "dataset-registry.schema.json").exists()


def test_valid_syn01_and_syn02_entries_pass():
    validate_dataset_entry(_valid_syn_entry(dataset_id="SYN-01"))
    validate_dataset_entry(
        _valid_syn_entry(
            dataset_id="SYN-02",
            dataset_name="synthetic_event_stream_v1",
            provenance="self-generated via metriage_data.synthetic.syn02 with explicit seed",
            dataset_card_path="docs/dataset-cards/SYN-02.md",
        )
    )


def test_missing_required_fields_rejected():
    for field in REQUIRED_DATASET_FIELDS:
        bad = _valid_syn_entry()
        bad.pop(field)
        with pytest.raises(ValueError, match=field):
            validate_dataset_entry(bad)


def test_real_patient_data_and_pii_rejected():
    with pytest.raises(ValueError, match="no_real_patient_data"):
        validate_dataset_entry(_valid_syn_entry(no_real_patient_data=False))
    with pytest.raises(ValueError, match="PII"):
        validate_dataset_entry(_valid_syn_entry(patient_id="P123"))
    with pytest.raises(ValueError, match="PII"):
        validate_dataset_entry(_valid_syn_entry(raw_audio="/tmp/a.wav"))


def test_unknown_licence_requires_blocked_and_needs_human():
    # Unblocked dataset with unknown licence must fail
    with pytest.raises(ValueError, match="licence"):
        validate_dataset_entry(_valid_syn_entry(licence="unknown", status="candidate", needs_human=True))
    # Blocked + needs_human=True with unknown licence is allowed
    validate_dataset_entry(_valid_syn_entry(licence="unknown", status="blocked", needs_human=True))


def test_cannot_silently_mark_verified():
    with pytest.raises(ValueError, match="verified"):
        validate_dataset_entry(_valid_syn_entry(verified=True))
