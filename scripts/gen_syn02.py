#!/usr/bin/env python3
"""Generate SYN-02 synthetic event stream (seeded; frozen contract v1; no PII; no real patient data)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from metriage_data import SCHEMA_VERSION
from metriage_data.streaming import write_jsonl
from metriage_data.synthetic import generate_syn02


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--validated-fraction", type=float, default=0.8)
    ap.add_argument("--correction-fraction", type=float, default=0.25)
    ap.add_argument("--out", required=True)
    ap.add_argument("--meta-out", help="optional path to write SYN-02.schema.json metadata descriptor")
    a = ap.parse_args()

    events = generate_syn02(
        a.n,
        seed=a.seed,
        validated_fraction=a.validated_fraction,
        correction_fraction=a.correction_fraction,
    )
    write_jsonl(a.out, events, overwrite=True)
    if a.meta_out:
        meta = {
            "schema_id": "metriage-tn/SYN-02/v1",
            "events_schema_version": SCHEMA_VERSION,
            "seed": a.seed,
            "n_cases": a.n,
            "validated_fraction": a.validated_fraction,
            "correction_fraction": a.correction_fraction,
            "event_refs": "schemas/events/*.schema.json; FUSION_RESULT + DOCTOR_VALIDATED",
            "synthetic": True,
            "no_real_patient_data": True,
        }
        mp = Path(a.meta_out)
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"wrote {a.n}-case SYN-02 ({len(events)} events) to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
