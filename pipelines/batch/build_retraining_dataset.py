#!/usr/bin/env python3
"""Spark-batch-equivalent retraining dataset build (`lite` reference implementation).

`production` PySpark variant mirrors this: pipelines/batch/build_retraining_dataset_spark.py.
VALIDATED + doctor labels + corrections -> clean -> de-dup + leakage log -> frozen
patient/source/cluster split -> reproducible manifest -> data/retraining + leakage log.
No PII. No real patient data. Not clinical.

Run: python pipelines/batch/build_retraining_dataset.py --warehouse <dir> --out <dir> [--seed S]
"""

from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path

import pyarrow.parquet as pq

from metriage_data import __version__ as PIPELINE_VERSION
from metriage_data.batch import (
    clean, dataset_version, frozen_split, leakage_and_dedup, validated_to_training_rows,
    verify_no_split_leakage,
)
from metriage_data.storage import ParquetWarehouse


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse", required=True, help="warehouse root (Parquet) OR a parquet file")
    ap.add_argument("--out", required=True, help="data/retraining output")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--split-key", default="subject_id", help="patient/source/cluster key")
    args = ap.parse_args()

    # read VALIDATED rows
    wp = Path(args.warehouse)
    validated: list[dict] = []
    if wp.is_file():
        validated = pq.read_table(wp).to_pylist()
    elif (wp / "doctor_validated").exists():
        validated = ParquetWarehouse(wp).read_table("doctor_validated")
    else:
        validated = ParquetWarehouse(wp).read_table("doctor_validated")

    rows = validated_to_training_rows(validated, split_key_field=args.split_key)
    rows, rejected = clean(rows)
    # normalize split key field
    for r in rows:
        r["split_key"] = r.get(args.split_key) or r.get("subject_id") or r.get("case_id") or r["event_id"]
        r["source_id"] = r.get("source_id") or r.get("source")

    rows, leakage = leakage_and_dedup(rows, split_key_field="split_key", source_field="source_id",
                                      class_field=None)
    split = frozen_split(rows, split_key_field="split_key", seed=args.seed)
    split_leakage = verify_no_split_leakage(split, split_key_field="split_key")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    wh = ParquetWarehouse(out)
    for s, rows_s in split.items():
        wh.write_partition("retraining", s, rows_s, part_name="part-0.parquet")

    model_versions: dict[str, str] = {}
    for r in rows:
        mv = r.get("model_versions")
        if isinstance(mv, dict):
            for k, val in mv.items():
                model_versions[str(k)] = str(val)

    dv = dataset_version(rows)
    leakage_rows = leakage.to_rows() + [{"check": "split_key_leakage", "result": len(split_leakage), "violations": split_leakage}]
    (out / "leakage_log.json").write_text(json.dumps(leakage_rows, indent=2, default=str))
    manifest = {
        "data_version": dv, "split_protocol": "frozen patient/source/cluster; never random image-level on near-dups",
        "seed": args.seed, "split_key": args.split_key,
        "config": {"split_key": args.split_key, "fractions": [0.7, 0.15, 0.15], "mode": "lite"},
        "command": f"python pipelines/batch/build_retraining_dataset.py --warehouse {args.warehouse} --out {args.out} --seed {args.seed} --split-key {args.split_key}",
        "environment": {"python": platform.python_version(), "package": "metriage-data", "mode": "lite"},
        "model_versions": model_versions,
        "pipeline_version": PIPELINE_VERSION,
        "n_train": len(split["train"]), "n_validation": len(split["validation"]), "n_test": len(split["test"]), "n_total": len(rows),
        "rejected_count": len(rejected), "test_used_to_choose_model": False,
        "synthetic": True, "no_real_patient_data": True, "not_clinical": True,
        "reproducible": True, "leakage_log": "leakage_log.json",
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
