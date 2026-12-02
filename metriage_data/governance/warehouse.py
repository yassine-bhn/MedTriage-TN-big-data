"""Warehouse model (`raw -> staging -> marts`) + cleaning/quality gate checks (`proposal`)."""

from __future__ import annotations

from typing import Any, Iterable

from ..batch import row_fingerprint
from ..events import validate_event
from ..privacy import assert_no_pii, find_pii
from .naming import FORBIDDEN_SYNONYMS, is_snake_case

ALLOWED_LAYERS = frozenset({"raw", "staging", "marts"})

_LAYER_PREFIXES = {
    "raw": ("raw_",),
    "staging": ("stg_",),
    "marts": ("int_", "fct_", "dim_", "mart_", "metric_"),
}


def validate_warehouse_model(model: dict[str, Any]) -> None:
    """Validate raw->staging->marts layers, grains, lineage, naming, and no-PII invariants."""
    assert_no_pii(model)
    if model.get("verified") is True:
        raise ValueError("warehouse model cannot silently mark verified=True")
    if model.get("no_real_patient_data") is not True:
        raise ValueError("warehouse model must declare no_real_patient_data=True")

    tables = model.get("tables")
    if not isinstance(tables, list) or not tables:
        raise ValueError("warehouse model must define non-empty tables list")

    by_name: dict[str, dict[str, Any]] = {}
    for t in tables:
        name = str(t.get("table_name", ""))
        layer = str(t.get("layer", ""))
        if layer not in ALLOWED_LAYERS:
            raise ValueError(f"table {name!r} has invalid layer {layer!r}")
        if not name.startswith(_LAYER_PREFIXES[layer]) or not is_snake_case(name):
            raise ValueError(f"table {name!r} violates naming convention for layer {layer!r}")

        grain = str(t.get("grain", "")).strip()
        if not grain:
            raise ValueError(f"table {name!r} missing required grain")

        if layer in ("raw", "staging") and t.get("contains_business_logic") is True:
            raise ValueError(f"layer {layer!r} table {name!r} must not contain business_logic")

        cols = t.get("columns") or []
        if not cols:
            raise ValueError(f"table {name!r} must declare columns")
        for col in cols:
            col_s = str(col)
            if col_s in FORBIDDEN_SYNONYMS or not is_snake_case(col_s):
                raise ValueError(f"PII/synonym/naming violation on column {col_s!r} in {name!r}")
            probs = find_pii({col_s: "placeholder"})
            if probs:
                raise ValueError(f"PII column {col_s!r} in {name!r}: {probs}")

        by_name[name] = t

    for name, t in by_name.items():
        if t["layer"] == "marts":
            deps = t.get("depends_on") or []
            if not deps:
                raise ValueError(f"mart table {name!r} must declare depends_on staging/marts")
            for dep in deps:
                if dep.startswith("raw_") or (dep in by_name and by_name[dep]["layer"] == "raw"):
                    raise ValueError(f"mart table {name!r} must not depend directly on raw layer ({dep!r})")


def evaluate_cleaning_batch(
    events: Iterable[dict[str, Any]],
    *,
    fail_on_rejected: bool = True,
) -> dict[str, Any]:
    """Screen, deduplicate by event_id, order by event_time, preserve rejected fingerprints, and reconcile counts."""
    raw_list = list(events)
    seen_ids: set[str] = set()
    kept: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    duplicates = 0

    for ev in raw_list:
        try:
            validate_event(ev, check_pii=True)
        except Exception as e:  # noqa: BLE001
            # Store fingerprint + reason only; never echo PII into rejected audit output.
            rejected.append({
                "reason": type(e).__name__,
                "row_fingerprint": row_fingerprint(ev) if isinstance(ev, dict) else "non_dict",
            })
            continue

        eid = ev["event_id"]
        if eid in seen_ids:
            duplicates += 1
            continue
        seen_ids.add(eid)
        kept.append(ev)

    # Order by event_time (emitted_at), never processing_time (ingested_at).
    kept.sort(key=lambda r: (str(r.get("emitted_at", "")), str(r.get("event_id", ""))))

    reconciled = len(raw_list) == (len(kept) + duplicates + len(rejected))
    if not reconciled:
        raise RuntimeError("batch count reconciliation failed")

    if fail_on_rejected and rejected:
        raise ValueError(f"quality gate failed loudly: {len(rejected)} rejected rows")

    return {
        "kept": kept,
        "rejected": rejected,
        "duplicates": duplicates,
        "reconciled": reconciled,
    }
