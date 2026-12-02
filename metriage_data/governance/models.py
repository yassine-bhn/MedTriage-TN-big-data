"""All-model readiness & no-promotion registry checks (`vision/models.md §4`, `ADR-0003`, `ADR-0005`)."""

from __future__ import annotations

from typing import Any

from ..privacy import assert_no_pii
from ..retraining import _has_tbd_or_default
from .naming import assert_safe_wording

FIXED_SLOTS = frozenset({"imaging"})

# Vetoable DEFAULT proposals until G0 freezes slot names; `fusion` is deterministic, not a model.
DEFAULT_PROPOSED_SLOTS = frozenset({
    "asr",
    "gatekeeper",
    "identifier_check",
    "symptom_extractor",
    "triage_router",
    "conditions_ranker",
    "bone_model_stretch",
})

REQUIRED_MODEL_REGISTRY_FIELDS = (
    "slot",
    "model_name",
    "model_version",
    "lane_and_agent",
    "source_url_or_commit",
    "licence",
    "licence_attribution",
    "gated",
    "gated_request_date",
    "gated_status",
    "base_weights",
    "training_data_ids",
    "training_data_version_or_hash",
    "dataset_card_path",
    "split_protocol",
    "leakage_log",
    "training_command",
    "training_config",
    "seed",
    "hardware",
    "session",
    "environment",
    "pipeline_version",
    "model_versions",
    "metrics_with_95ci",
    "calibration",
    "safety_metrics_under_triage_rate",
    "safety_metrics_red_flag_recall",
    "safety_non_regression",
    "export_onnx",
    "onnx_opset",
    "onnx_size",
    "cpu_latency",
    "known_limitations",
    "intended_use",
    "out_of_scope_use",
    "model_card_path",
    "status",
    "reviewed_by",
    "clinical_signoff",
    "legal_licence_signoff",
    "owner",
    "contact",
    "version_date",
    "proposal_vs_verified",
    "needs_human",
)


def validate_s0_registry_state(registry: dict[str, Any], promotion_lines: list[str]) -> None:
    """Assert S0 keeps empty model slots and zero promotions."""
    assert_no_pii(registry)
    if registry.get("slots") != {}:
        raise ValueError("S0 model_versions.json must keep empty slots until registered")
    if registry.get("history") != []:
        raise ValueError("S0 model_versions.json must keep empty history")
    if promotion_lines:
        raise ValueError("S0 promotions.jsonl must remain empty (promotion only Sprint 6 ADR-0005)")


def validate_model_readiness_entry(entry: dict[str, Any], *, for_promotion: bool = False) -> None:
    """Validate registry fields, G0 slot rules, no-PII/wording, and Sprint-6 promotion gates."""
    assert_no_pii(entry)
    for field in REQUIRED_MODEL_REGISTRY_FIELDS:
        if field not in entry:
            raise ValueError(f"missing required model registry field: {field}")

    if entry.get("no_real_patient_data") is False or entry.get("no_pii") is False:
        raise ValueError("no_real_patient_data and no_pii cannot be False")
    if entry.get("proposal_vs_verified") == "verified" and entry.get("needs_human") is not False:
        raise ValueError("cannot mark verified while needs_human is True")

    slot = str(entry["slot"])
    if slot == "fusion":
        raise ValueError("fusion is deterministic logic, not a model slot")
    if slot not in FIXED_SLOTS:
        slot_status = str(entry.get("slot_status", "DEFAULT"))
        if slot_status == "frozen":
            raise ValueError(f"non-fixed slot {slot!r} cannot be frozen before G0 human sign-off")

    for val in entry.values():
        if isinstance(val, str):
            assert_safe_wording(val)

    if for_promotion:
        if entry.get("sprint") != "S6":
            raise ValueError("model promotion is only permitted in Sprint 6 via ADR-0005 gate")
        if _has_tbd_or_default(entry):
            raise ValueError("promotion entry cannot contain TBD or DEFAULT placeholders")
        if not entry.get("safety_non_regression"):
            raise ValueError("promotion requires safety_non_regression=True")
        if not (entry.get("clinical_signoff") and entry.get("legal_licence_signoff")):
            raise ValueError("promotion requires human clinical_signoff and legal_licence_signoff")
        if str(entry.get("reviewed_by", "")).lower() in ("", "pending", "tbd"):
            raise ValueError("promotion requires signed reviewed_by (human clinician)")
        if str(entry.get("owner", "")).lower() in ("", "unknown", "tbd"):
            raise ValueError("promotion requires named first promotion owner (needs-human)")
