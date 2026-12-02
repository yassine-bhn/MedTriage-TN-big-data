#!/usr/bin/env python3
"""Generate SYN-01 synthetic triage conversations (seeded; no real patient data; no PII)."""
from __future__ import annotations
import argparse, json
from metriage_data.synthetic import generate_syn01

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--out")
    a = ap.parse_args()
    data = generate_syn01(a.n, seed=a.seed)
    s = json.dumps(data, ensure_ascii=False, indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f: f.write(s)
    else:
        print(s)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
