#!/usr/bin/env python3
"""SYN-02 -> validate -> dedup -> rejected -> landing -> HDFS-Parquet/local warehouse + HBase.

`lite` one-shot (no Kafka). `production` Kafka variant: pipelines/streaming/kafka_to_warehouse_spark.py.
Run: python pipelines/streaming/run_streaming_lite.py --out <dir> [--n N --seed S]
No PII. No real patient data.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from metriage_data.synthetic import generate_syn02
from metriage_data.storage import HBaseLite, ParquetWarehouse
from metriage_data.streaming import read_jsonl, stream_events_to_warehouse


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="output root (data/...)")
    ap.add_argument("--events", help="JSONL events input; if omitted, generate SYN-02")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    out = Path(args.out)
    events = read_jsonl(args.events) if args.events else iter(generate_syn02(args.n, seed=args.seed))

    warehouse = ParquetWarehouse(out / "warehouse")
    hbase = HBaseLite(out / "hbase")
    res = stream_events_to_warehouse(
        events, warehouse=warehouse, hbase=hbase,
        landing_dir=out / "staging" / "landing", rejected_dir=out / "rejected",
    )
    summary = {"accepted": res.accepted, "rejected": res.rejected, "duplicates": res.duplicates,
               "rejected_path": res.rejected_path, "hbase_predictions": hbase.count("predictions"),
               "hbase_feedback": hbase.count("feedback")}
    (out / "staging").mkdir(parents=True, exist_ok=True)
    (out / "staging" / "stream_result.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
