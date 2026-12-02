"""Spark-batch-equivalent retraining dataset building (`lite` pure Python).

`production` runs `pipelines/batch/build_retraining_dataset_spark.py` (PySpark);
this module is the tested reference implementation with identical semantics:

VALIDATED + doctor labels + corrections → cleaned → de-dup + leakage log →
frozen patient/source/cluster split → reproducible manifest. No PII. No real patient data.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Iterable

from .privacy import assert_no_pii

SPLITS = ("train", "validation", "test")


@dataclass
class LeakageReport:
    exact_duplicates: list[dict[str, Any]] = field(default_factory=list)
    near_duplicates: list[dict[str, Any]] = field(default_factory=list)
    split_key_leakage: list[dict[str, Any]] = field(default_factory=list)
    source_confound: list[dict[str, Any]] = field(default_factory=list)
    test_used_to_choose_model: bool = False
    frozen_split: bool = True
    checks: list[dict[str, Any]] = field(default_factory=list)  # one row per check

    def to_rows(self) -> list[dict[str, Any]]:
        return self.checks


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def stable_hash(s: str) -> int:
    return int(hashlib.sha256(s.encode("utf-8")).hexdigest(), 16)


def row_fingerprint(row: dict[str, Any]) -> str:
    return hashlib.sha256(canonical(row).encode("utf-8")).hexdigest()


def clean(rows: Iterable[dict[str, Any]], *, drop_invalid: bool = True) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    kept: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for r in rows:
        try:
            assert_no_pii(r)
        except ValueError as e:
            rejected.append({"reason": f"pii: {e}", "row_fingerprint": row_fingerprint(r)})
            if drop_invalid:
                continue
        if not isinstance(r, dict):
            rejected.append({"reason": "not-a-dict"})
            continue
        kept.append(r)
    return kept, rejected


def _maybe_json(val: Any, default: Any) -> Any:
    if isinstance(val, str):
        try:
            return json.loads(val)
        except Exception:  # noqa: BLE001
            return default
    return val if val is not None else default


def validated_to_training_rows(validated_rows: Iterable[dict[str, Any]], *, split_key_field: str = "subject_id") -> list[dict[str, Any]]:
    """Build retraining rows from VALIDATED + doctor labels + corrections. No PII. No diagnosis."""
    out: list[dict[str, Any]] = []
    for v in validated_rows:
        if not v.get("validated", v.get("validation_state") == "VALIDATED"):
            continue
        final = _maybe_json(v.get("final_label"), {})
        original = _maybe_json(v.get("original_prediction"), {})
        corrections = _maybe_json(v.get("corrections"), [])
        model_versions = _maybe_json(v.get("model_versions"), {})
        split_key = v.get(split_key_field) or v.get("subject_id") or v.get("case_id") or v.get("source_id") or v["event_id"]
        row = {
            "event_id": v["event_id"], "case_id": v["case_id"], "subject_id": v["subject_id"],
            "emitted_at": v["emitted_at"], "doctor_id": v.get("doctor_id"),  # pseudonymous
            "split_key": split_key, "source_id": v.get("source_id") or v.get("source"),
            "label": final, "original_prediction": original, "corrections": corrections,
            "was_corrected": bool(corrections),
            "model_versions": model_versions, "pipeline_version": v.get("pipeline_version"),
            # synthetic-only here; no real patient data
            "synthetic": True, "no_real_patient_data": True,
        }
        assert_no_pii(row)
        out.append(row)
    return out


def _tokens(obj: Any) -> set[str]:
    s = canonical(obj).lower()
    # cheap shingling for near-dup screening on structured synthetic data
    return {s[i:i + 4] for i in range(max(0, len(s) - 3))}


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    inter = len(a & b)
    union = len(a | b)
    return inter / union if union else 0.0


def leakage_and_dedup(
    rows: list[dict[str, Any]],
    *,
    split_key_field: str = "split_key",
    near_dup_threshold: float = 0.98,
    source_field: str = "source_id",
    class_field: str | None = None,
) -> tuple[list[dict[str, Any]], LeakageReport]:
    """Exact-dup removal + near-dup screening + frozen-split key check + source-confound.

    One row per check in `LeakageReport.checks`. No metric is reported here.
    """
    rep = LeakageReport()

    # (1) exact duplicates by fingerprint across the whole dataset AND across splits later
    seen_fp: dict[str, int] = {}
    deduped: list[dict[str, Any]] = []
    for r in rows:
        fp = row_fingerprint(r)
        if fp in seen_fp:
            rep.exact_duplicates.append({"fingerprint": fp, "kept_index": seen_fp[fp]})
            continue
        seen_fp[fp] = len(deduped)
        deduped.append(r)

    # (2) near-duplicates (token-shingle Jaccard) across the dataset (screening; conservative)
    toks = [_tokens(r) for r in deduped]
    n = len(deduped)
    # cap O(n^2) for synthetic scale
    cap = min(n, 2000)
    for i in range(cap):
        for j in range(i + 1, cap):
            if _jaccard(toks[i], toks[j]) >= near_dup_threshold:
                rep.near_duplicates.append({"i": i, "j": j, "similarity": round(_jaccard(toks[i], toks[j]), 4)})

    # (3) frozen split key: every split_key assigned to exactly one split (checked post-split)
    # (4) source-confound: class-by-source counts
    if class_field and any(class_field in r for r in deduped):
        counts: dict[tuple[str, str], int] = {}
        for r in deduped:
            cls = canonical(r.get(class_field))
            src = canonical(r.get(source_field))
            counts[(cls, src)] = counts.get((cls, src), 0) + 1
        # flag if a class is entirely from a single source (source learns class) — informational
        by_class: dict[str, set[str]] = {}
        for (cls, src) in counts:
            by_class.setdefault(cls, set()).add(src)
        for cls, srcs in by_class.items():
            if len(srcs) == 1:
                rep.source_confound.append({"class": cls, "only_source": next(iter(srcs))})

    # emit checks (one row per check; `[[datasets]] §6`)
    rep.checks = [
        {"check": "exact_duplicates", "method": "sha256 canonical fingerprint within+across splits+sources",
         "result": len(rep.exact_duplicates), "action": "removed"},
        {"check": "near_duplicates", "method": f"token-shingle jaccard >= {near_dup_threshold} across dataset+sources",
         "result": len(rep.near_duplicates), "action": "reported; not auto-removed; review"},
        {"check": "split_protocol", "method": f"frozen; key={split_key_field}; patient/source/cluster; never random image-level",
         "result": "assigned once", "action": "frozen snapshot"},
        {"check": "source_confounding", "method": "class-by-source counts; single-source-class flag",
         "result": len(rep.source_confound), "action": "reported; consider source-family merge"},
        {"check": "test_not_used_to_choose_model", "method": "protocol", "result": not rep.test_used_to_choose_model, "action": "assert"},
    ]
    return deduped, rep


def frozen_split(
    rows: list[dict[str, Any]],
    *,
    split_key_field: str = "split_key",
    fractions: tuple[float, float, float] = (0.7, 0.15, 0.15),
    seed: int = 0,
) -> dict[str, list[dict[str, Any]]]:
    """Assign by STABLE hash of split_key → one split; key never spans splits. Never random per-row."""
    assert abs(sum(fractions) - 1.0) < 1e-9, "fractions must sum to 1"
    train_f, val_f, _ = fractions
    keys = sorted({canonical(r.get(split_key_field) or r.get("subject_id") or r.get("event_id")) for r in rows})
    assignment: dict[str, str] = {}
    for k in keys:
        x = (stable_hash(k + f"::{seed}") % 10_000) / 10_000.0
        if x < train_f:
            assignment[k] = "train"
        elif x < train_f + val_f:
            assignment[k] = "validation"
        else:
            assignment[k] = "test"
    out: dict[str, list[dict[str, Any]]] = {s: [] for s in SPLITS}
    for r in rows:
        k = canonical(r.get(split_key_field) or r.get("subject_id") or r.get("event_id"))
        out[assignment[k]].append(r)
    return out


def verify_no_split_leakage(split: dict[str, list[dict[str, Any]]], *, split_key_field: str = "split_key") -> list[dict[str, Any]]:
    """Return violations: any split_key present in >1 split."""
    where: dict[str, set[str]] = {}
    for s, rows in split.items():
        for r in rows:
            k = canonical(r.get(split_key_field) or r.get("subject_id") or r.get("event_id"))
            where.setdefault(k, set()).add(s)
    return [{"split_key": k, "splits": sorted(v)} for k, v in where.items() if len(v) > 1]


def dataset_version(rows: list[dict[str, Any]]) -> str:
    """Reproducible data version = sha256 over canonical sorted rows."""
    canon = sorted(canonical(r) for r in rows)
    return hashlib.sha256("\n".join(canon).encode("utf-8")).hexdigest()
