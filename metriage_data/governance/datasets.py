"""Synthetic-only dataset governance validator (`S0-11`, `01-decisions §7`, `vision/datasets.md`)."""

from __future__ import annotations

from typing import Any

from ..privacy import assert_no_pii
from .naming import assert_safe_wording

REQUIRED_DATASET_FIELDS = (
    "dataset_id",
    "dataset_version",
    "data_owner",
    "licence",
    "licence_attribution",
    "provenance",
    "status",
    "data_classification",
    "no_real_patient_data",
    "no_pii",
    "split_protocol",
    "leakage_log",
)

ALLOWED_STATUSES = frozenset({"candidate", "approved", "in-use", "retired", "blocked", "rejected"})
ALLOWED_CLASSIFICATIONS = frozenset({"synthetic", "public", "volunteer_local_eval_only"})
_UNCLEAR_LICENCE_TOKENS = frozenset({"", "unknown", "tbd", "unclear", "none", "n/a"})


def validate_dataset_entry(entry: dict[str, Any]) -> None:
    """Validate a dataset registry proposal entry; fail loudly on missing governance or PII."""
    assert_no_pii(entry)
    for field in REQUIRED_DATASET_FIELDS:
        val = entry.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            raise ValueError(f"missing required dataset governance field: {field}")

    if entry.get("no_real_patient_data") is not True:
        raise ValueError("no_real_patient_data must be True (no real patient data in v1)")
    if entry.get("no_pii") is not True:
        raise ValueError("no_pii must be True")

    status = str(entry["status"])
    if status not in ALLOWED_STATUSES:
        raise ValueError(f"invalid status {status!r}; allowed={sorted(ALLOWED_STATUSES)}")

    classification = str(entry["data_classification"])
    if classification not in ALLOWED_CLASSIFICATIONS:
        raise ValueError(f"invalid data_classification {classification!r}")

    if entry.get("verified") is True:
        raise ValueError("dataset entry cannot silently mark verified=True")

    licence = str(entry["licence"]).strip().lower()
    if licence in _UNCLEAR_LICENCE_TOKENS:
        if not (status == "blocked" and entry.get("needs_human") is True):
            raise ValueError("unclear or unknown licence must set status='blocked' and needs_human=True")

    for val in entry.values():
        if isinstance(val, str):
            assert_safe_wording(val)
