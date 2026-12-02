#!/usr/bin/env python3
"""Run Q1-Q4 analytical queries over `lite` Parquet warehouse, HBaseLite, and retraining splits.

No PII. Synthetic/pseudonymous only. Not clinical truth.
"""

from __future__ import annotations

import argparse
import json

from metriage_data.queries import (
    q1_fusion_per_day,
    q2_validation_corrections,
    q3_retraining_split,
    q4_hbase_recent_predictions,
)
from metriage_data.storage import HBaseLite, ParquetWarehouse


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--warehouse", required=True)
    ap.add_argument("--hbase", required=True)
    ap.add_argument("--retraining", required=True)
    ap.add_argument("--case-id", default=None)
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    wh = ParquetWarehouse(args.warehouse)
    hb = HBaseLite(args.hbase)
    rt = ParquetWarehouse(args.retraining)

    report = {
        "q1_fusion_per_day": q1_fusion_per_day(wh),
        "q2_validation_corrections": q2_validation_corrections(wh),
        "q3_retraining_split": q3_retraining_split(rt),
        "q4_hbase_recent_predictions": q4_hbase_recent_predictions(hb, case_id=args.case_id, limit=args.limit),
        "synthetic_or_non_clinical": True,
        "not_verified": True,
    }
    print(json.dumps(report, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
