#!/usr/bin/env python3
"""One complete retraining cycle incl. Sprint-6 gate (`lite` reference; synthetic-only).

Loads a frozen-split retraining dataset, runs the `lite` reference retrainer,
applies `ADR-0005` gate, writes promotion log + `model_versions` registry + model-card stub.
**Promotion requires owner_approved + clinical sign-off (`needs-human`); not clinical; not verified.**
Real model training `[[Clinical AI - ML]]`. `G3` needs >=1 promoted + >=1 rejected.

Run: python pipelines/retraining/retrain_and_gate.py --retraining data/retraining --out models [--owner-approved] [--clinical-signoff]
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

from metriage_data.retraining import append_promotion_log, evaluate_gate, g3_status, run_retraining_lite
from metriage_data.storage import ParquetWarehouse


def _read_split(retraining_root: Path) -> dict[str, list[dict]]:
    wh = ParquetWarehouse(retraining_root)
    base = retraining_root / "retraining"
    split = {"train": [], "validation": [], "test": []}
    for s in split:
        d = base / f"partition={s}"
        if d.exists():
            for p in sorted(d.rglob("*.parquet")):
                split[s].extend(_denorm(pq.read_table(p).to_pylist()))
    return split


def _denorm(rows: list[dict]) -> list[dict]:
    """ParquetWarehouse jsonifies nested values; restore them."""
    import json as _json
    out = []
    for r in rows:
        nr = {}
        for k, v in r.items():
            if isinstance(v, str) and v[:1] in ("{", "["):
                try:
                    nr[k] = _json.loads(v)
                    continue
                except Exception:  # noqa: BLE001
                    pass
            nr[k] = v
        out.append(nr)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--retraining", required=True, help="data/retraining root")
    ap.add_argument("--out", required=True, help="models output root")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--owner-approved", action="store_true", help="first-promotion owner approval (needs-human)")
    ap.add_argument("--clinical-signoff", action="store_true", help="clinical sign-off (needs-human)")
    ap.add_argument("--licence-recorded", action="store_true", help="licence+attribution recorded (S0-11); blocked if unclear (needs-human)")
    ap.add_argument("--reviewed", action="store_true", help=">=1 review (needs-human)")
    ap.add_argument("--ci-green", action="store_true", help="CI green (needs-human)")
    ap.add_argument("--champion", help="champion metrics JSON file for regression check")
    ap.add_argument("--day", default=None, help="ISO date for registry log (defaults to current UTC date)")
    ap.add_argument("--slot", default="triage", help="model slot name (default: triage; G0 freezes non-imaging slots)")
    args = ap.parse_args()

    rt = Path(args.retraining)
    split = _read_split(rt)
    leakage_log = json.loads((rt / "leakage_log.json").read_text()) if (rt / "leakage_log.json").exists() else []

    # reconstruct leakage-checked rows: training rows are stored as JSON strings in some columns; read raw fallback
    # (ParquetWarehouse jsonifies nested; metrics read what's available)
    result = run_retraining_lite(split, seed=args.seed, slot=args.slot, leakage_report=leakage_log,
                                 data_version=(json.loads((rt / "manifest.json").read_text())["data_version"]
                                               if (rt / "manifest.json").exists() else None))
    cand_metrics = result["metrics"]["validation"]
    champion_metrics = json.loads(Path(args.champion).read_text()) if args.champion else None

    gate = evaluate_gate(
        cand_metrics, champion_metrics, candidate_manifest=result["manifest"],
        ci_green=args.ci_green, reviewed=args.reviewed, no_pii=True, licence_recorded=args.licence_recorded, reproducible=True,
        clinical_signoff=args.clinical_signoff, owner_approved=args.owner_approved,
        champion_version=None,
    )

    out = Path(args.out)
    (out / "registry").mkdir(parents=True, exist_ok=True)
    promo_log = out / "registry" / "promotions.jsonl"

    day = args.day or datetime.now(timezone.utc).date().isoformat()
    entry = {"day": day, "slot": result["candidate"]["slot"], "candidate": result["candidate"]["version"],
             "champion_before": None, "gate_result": gate["checks"], "decision": gate["decision"],
             "approver": "owner(needs-human)" if args.owner_approved else None, "needs_human": gate["needs_human"],
             "synthetic": True, "not_verified": True, "metrics": cand_metrics}
    append_promotion_log(promo_log, entry)

    # registry model_versions (only champion promotion would add; we record candidate always; promote only if gate.promote)
    mv_path = out / "registry" / "model_versions.json"
    mv = json.loads(mv_path.read_text()) if mv_path.exists() else {"slots": {}, "history": []}
    slot = result["candidate"]["slot"]
    version = result["candidate"]["version"]
    mv["history"].append({"slot": slot, "version": version, "decision": gate["decision"], "day": day, "synthetic": True})
    if gate["promote"]:
        mv["slots"].setdefault(slot, {})["champion"] = version
    mv["slots"].setdefault(slot, {})["candidate"] = version
    mv_path.write_text(json.dumps(mv, indent=2))

    # model-card stub (never diagnosis; not verified; needs-human)
    card_dir = out / "model-cards"
    card_dir.mkdir(parents=True, exist_ok=True)
    (card_dir / f"{slot}-{version}.md").write_text(
        f"# Model card (stub) — {slot} {version}\n\n"
        "- **Status:** candidate; **not promoted** unless gate; **synthetic-only**; **not clinical**; **not verified**; `needs-human`.\n"
        "- **Wording:** findings for the doctor to review; possible causes to discuss with a doctor; **never diagnosis**.\n"
        "- **Gate:** `ADR-0005`; no regression under-triage + red-flag recall; safety non-regression; metrics+95%CI; calibration; reproducible.\n"
        f"- **Reproducible:** data_version + config + seed + command + env; see `retraining_manifest.json`.\n"
        "- **Licence/attribution:** `TBD`/`blocked` if unclear; **not invented**; QA steward.\n"
    )
    (card_dir / f"{slot}-{version}-retraining_manifest.json").write_text(json.dumps(result["manifest"], indent=2, default=str))

    summary = {"gate": gate, "candidate": result["candidate"], "promotion_log": str(promo_log),
               "model_versions": str(mv_path), "g3": g3_status(promo_log),
               "synthetic": True, "not_verified": True, "needs_human": True}
    (out / "last_cycle.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
