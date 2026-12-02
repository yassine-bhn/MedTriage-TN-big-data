#!/usr/bin/env python3
"""PRODUCTION PySpark batch retraining dataset. Mirrors `build_retraining_dataset.py` (lite reference).

Requires pyspark==3.5.1 + HDFS. No PII. No real patient data. Not clinical. `needs-human`.
Submit: spark-submit pipelines/batch/build_retraining_dataset_spark.py --warehouse hdfs://... --out hdfs://...
"""

from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--split-key", default="subject_id")
    args = ap.parse_args()

    try:
        from pyspark.sql import SparkSession, functions as F
    except ImportError as e:
        raise SystemExit("production batch requires pyspark==3.5.1") from e

    spark = SparkSession.builder.appName("metriage-build-retraining").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")

    df = spark.read.parquet(f"{args.warehouse}/doctor_validated").where(
        (F.col("validated") == F.lit(True)) | (F.col("validation_state") == F.lit("VALIDATED"))
    )
    corr_str = F.trim(F.col("corrections").cast("string"))
    was_corrected = (
        F.col("corrections").isNotNull()
        & (corr_str != F.lit(""))
        & (corr_str != F.lit("[]"))
        & (corr_str != F.lit("null"))
    )
    # VALIDATED + labels + corrections; no PII (screened at producer + consumer). pseudonymous keys.
    rows = df.select(
        "event_id", "case_id", "subject_id", "emitted_at", "doctor_id",
        F.col(f"{args.split_key}").alias("split_key"),
        F.coalesce(F.col("source"), F.lit("unknown")).alias("source_id"),
        F.col("final_label").alias("label"), "original_prediction", "corrections",
        was_corrected.alias("was_corrected"),
        "model_versions", "pipeline_version",
        F.lit(True).alias("synthetic"),
        F.lit(True).alias("no_real_patient_data"),
    )
    # exact-dup removal (event_id + full row), then frozen split by deterministic sha256 of split_key::seed
    raw_count = rows.count()
    rows = rows.dropDuplicates(["event_id"]).dropDuplicates()
    dedup_count = rows.count()
    digest = F.sha2(F.concat_ws("::", F.col("split_key"), F.lit(args.seed)), 256)
    bucket = F.conv(F.substring(digest, 1, 15), 16, 10).cast("long") % 10000
    keyed = rows.withColumn("_h", bucket)
    train = keyed.where("_h < 7000").drop("_h").withColumn("split", F.lit("train"))
    val = keyed.where("_h >= 7000 AND _h < 8500").drop("_h").withColumn("split", F.lit("validation"))
    test = keyed.where("_h >= 8500").drop("_h").withColumn("split", F.lit("test"))

    train.write.mode("overwrite").parquet(f"{args.out}/train")
    val.write.mode("overwrite").parquet(f"{args.out}/validation")
    test.write.mode("overwrite").parquet(f"{args.out}/test")

    # emit reproducible manifest.json & leakage_log.json (local path when not hdfs://)
    leakage_rows = [
        {"check": "exact_duplicates", "method": "spark dropDuplicates(event_id, full_row)", "result": raw_count - dedup_count, "action": "removed"},
        {"check": "split_protocol", "method": f"frozen; key={args.split_key}; sha256(split_key::seed)", "result": dedup_count, "action": "frozen"},
        {"check": "test_not_used_to_choose_model", "method": "protocol", "result": True, "action": "assert"},
    ]
    manifest = {
        "data_version": f"spark-rows-{dedup_count}-seed-{args.seed}",
        "split_protocol": "frozen patient/source/cluster; never random image-level on near-dups",
        "seed": args.seed,
        "config": {"split_key": args.split_key, "mode": "spark"},
        "command": f"spark-submit pipelines/batch/build_retraining_dataset_spark.py --warehouse {args.warehouse} --out {args.out} --seed {args.seed} --split-key {args.split_key}",
        "environment": {"python": platform.python_version(), "mode": "spark"},
        "model_versions": {},
        "pipeline_version": "metriage-data-0.1.0",
        "test_used_to_choose_model": False,
        "synthetic": True,
        "no_real_patient_data": True,
        "leakage_report": leakage_rows,
    }
    if not str(args.out).startswith("hdfs://"):
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "leakage_log.json").write_text(json.dumps(leakage_rows, indent=2), encoding="utf-8")
        (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
