"""Executable `lite` equivalents of `pipelines/queries/q1..q4` over Parquet + HBaseLite.

No PII. Synthetic/pseudonymous only. Not clinical truth.
"""

from __future__ import annotations

import json
from collections import defaultdict
from typing import Any

import pyarrow.parquet as pq

from .storage import PREDICTIONS_TABLE, HBaseLite, ParquetWarehouse


def _parse_json(val: Any, default: Any) -> Any:
    if isinstance(val, str):
        try:
            return json.loads(val)
        except Exception:  # noqa: BLE001
            return default
    return val if val is not None else default


def q1_fusion_per_day(warehouse: ParquetWarehouse) -> list[dict[str, Any]]:
    """Q1 (L4): fusion results per UTC day + urgency mix + red_flag count + avg confidence."""
    rows = warehouse.read_table("fusion_result")
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        day = str(r.get("emitted_at", ""))[:10]
        urgency = str(r.get("urgency", "UNKNOWN"))
        groups[(day, urgency)].append(r)

    out: list[dict[str, Any]] = []
    for (day, urgency), grp in sorted(groups.items()):
        confs = [float(r["confidence"]) for r in grp if r.get("confidence") is not None]
        out.append({
            "day": day,
            "urgency": urgency,
            "n": len(grp),
            "red_flag_n": sum(1 for r in grp if bool(r.get("red_flag"))),
            "avg_confidence": round(sum(confs) / len(confs), 4) if confs else None,
        })
    return out


def q2_validation_corrections(warehouse: ParquetWarehouse) -> list[dict[str, Any]]:
    """Q2 (L4): doctor-validated counts + correction rate per original specialty."""
    rows = warehouse.read_table("doctor_validated")
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        orig = _parse_json(r.get("original_prediction"), {})
        specialty = str((orig or {}).get("specialty") or "unknown")
        groups[specialty].append(r)

    out: list[dict[str, Any]] = []
    for specialty, grp in groups.items():
        corrected_n = sum(1 for r in grp if len(_parse_json(r.get("corrections"), [])) > 0)
        validated_n = len(grp)
        out.append({
            "specialty": specialty,
            "validated_n": validated_n,
            "corrected_n": corrected_n,
            "correction_rate": round(corrected_n / validated_n, 4) if validated_n else 0.0,
        })
    out.sort(key=lambda r: (-r["validated_n"], r["specialty"]))
    return out


def q3_retraining_split(retraining_warehouse: ParquetWarehouse) -> list[dict[str, Any]]:
    """Q3 (L4): frozen-split sizes + corrected share for retraining reproducibility."""
    base = retraining_warehouse.root / "retraining"
    if not base.exists():
        return []
    out: list[dict[str, Any]] = []
    for part_dir in sorted(base.glob("partition=*")):
        split = part_dir.name.split("=", 1)[1]
        rows: list[dict[str, Any]] = []
        for pf in sorted(part_dir.glob("*.parquet")):
            rows.extend(pq.read_table(pf).to_pylist())
        out.append({
            "split": split,
            "n": len(rows),
            "corrected_n": sum(1 for r in rows if bool(r.get("was_corrected"))),
        })
    return out


def q4_hbase_recent_predictions(
    hbase: HBaseLite,
    *,
    case_id: str | None = None,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """Q4 (L4, HBase `predictions`): recent predictions, optionally filtered by pseudonymous case_id."""
    if case_id:
        return hbase.prefix_scan(PREDICTIONS_TABLE, f"{case_id}#", limit=limit)
    rows = list(hbase.scan(PREDICTIONS_TABLE))
    rows.sort(key=lambda r: str(r.get("rowkey", "")), reverse=True)
    return rows[:limit]
