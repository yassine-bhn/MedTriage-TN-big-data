#!/usr/bin/env python3
"""SYN-02 synthetic event stream.

`lite`: write JSONL. `production`: also publish to Kafka topics (kafka-python optional).
Run: python pipelines/streaming/syn02_producer.py --out events.jsonl [--kafka bootstrap] [--n N --seed S]
No PII. No real patient data. Seeded.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from metriage_data.streaming import TOPIC_FUSION, TOPIC_VALIDATED, event_topic, write_jsonl
from metriage_data.synthetic import generate_syn02


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="JSONL output (lite)")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--kafka", help="bootstrap servers; if set, produce to Kafka topics (production)")
    args = ap.parse_args()

    events = generate_syn02(args.n, seed=args.seed)
    if args.out:
        write_jsonl(args.out, events, overwrite=True)
    if args.kafka:
        from collections import defaultdict
        from metriage_data.streaming import kafka_produce

        by_topic: dict[str, list[dict]] = defaultdict(list)
        for ev in events:
            by_topic[event_topic(ev["event_type"])].append(ev)
        for topic, batch in by_topic.items():
            kafka_produce(topic, batch, bootstrap_servers=args.kafka)
    print(json.dumps({"events": len(events), "out": args.out, "kafka": args.kafka,
                      "topics": [TOPIC_FUSION, TOPIC_VALIDATED]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
