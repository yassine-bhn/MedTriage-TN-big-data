#!/usr/bin/env python3
"""Prepare non-clinical minimal subset for `EXT-FEDMML-ED-TRIAGE` once raw CSV is supplied.

- Never downloads from Hugging Face (raw access remains `blocked`/HTTP 401 until human grant).
- Keeps only `chief_complaint`, `clinical_notes`, original `esi_level`, and provenance metadata.
- Drops demographics, vitals, labs, `encounter_id`, `patient_id` (used only internally to hash `split_key`).
- Deterministic patient-level frozen split (`sha256` bucket), exact dedup, `assert_no_pii`.
- No silent mapping from ESI to MedTriage-TN `final_label`; not clinically verified.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from metriage_data import __version__ as PIPELINE_VERSION
from metriage_data.batch import dataset_version
from metriage_data.privacy import assert_no_pii

KEEP_COLUMNS = (
    "chief_complaint",
    "clinical_notes",
    "esi_level",
    "language",
    "synthetic",
    "no_real_patient_data",
    "license",
    "source_id",
    "split",
)


def _split_for_patient(patient_key: str, seed: int) -> tuple[str, str]:
    raw_key = f"{patient_key}::{seed}" if seed != 7 else patient_key
    key_hash = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()
    bucket = int(key_hash[:8], 16) % 10_000
    if bucket < 7000:
        split = "train"
    elif bucket < 8500:
        split = "validation"
    else:
        split = "test"
    return key_hash, split


def _dedup_key(chief_complaint: str, clinical_notes: str, esi_level: str) -> str:
    norm = (
        " ".join(chief_complaint.strip().lower().split()),
        " ".join(clinical_notes.strip().lower().split()),
        esi_level.strip(),
    )
    return hashlib.sha256(json.dumps(norm).encode("utf-8")).hexdigest()


def prepare(raw_csv: Path, out_dir: Path, *, seed: int = 7) -> dict[str, Any]:
    if not raw_csv.is_file():
        raise FileNotFoundError(f"raw dataset file not found (HF access blocked/needs-human): {raw_csv}")

    out_dir.mkdir(parents=True, exist_ok=True)
    seen_content: set[str] = set()
    cleaned_rows: list[dict[str, Any]] = []
    split_assignments: dict[str, str] = {}
    exact_dups = 0
    raw_count = 0

    with raw_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_count += 1
            patient_key = str(row.get("patient_id") or row.get("encounter_id") or f"row-{raw_count}")
            key_hash, split = _split_for_patient(patient_key, seed)
            split_assignments.setdefault(key_hash, split)

            cc = str(row.get("chief_complaint") or "").strip()
            notes = str(row.get("clinical_notes") or "").strip()
            esi = str(row.get("esi_level") or "").strip()

            dk = _dedup_key(cc, notes, esi)
            if dk in seen_content:
                exact_dups += 1
                continue
            seen_content.add(dk)

            rec = {
                "chief_complaint": cc,
                "clinical_notes": notes,
                "esi_level": esi,
                "language": "en",
                "synthetic": True,
                "no_real_patient_data": True,
                "license": "CC-BY-4.0",
                "source_id": "EXT-FEDMML-ED-TRIAGE",
                "split": split,
            }
            assert_no_pii(rec)
            cleaned_rows.append(rec)

    cleaned_csv = out_dir / "cleaned.csv"
    with cleaned_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(KEEP_COLUMNS))
        writer.writeheader()
        writer.writerows(cleaned_rows)

    table = pa.Table.from_pylist(cleaned_rows) if cleaned_rows else pa.table({k: [] for k in KEEP_COLUMNS})
    pq.write_table(table, out_dir / "cleaned.parquet")

    with (out_dir / "split_assignments.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["split_key_hash", "split", "source_id"])
        writer.writeheader()
        for kh, sp in sorted(split_assignments.items()):
            writer.writerow({"split_key_hash": kh, "split": sp, "source_id": "EXT-FEDMML-ED-TRIAGE"})

    leakage_report = [
        {"check": "exact_duplicates", "method": "sha256 normalized (chief_complaint, clinical_notes, esi_level)", "result": exact_dups, "action": "removed"},
        {"check": "near_duplicates", "method": "not_run_in_bootstrap", "result": "unknown", "action": "needs-human before any metric"},
        {"check": "split_protocol", "method": "frozen patient-level sha256(split_key) bucket 70/15/15; raw patient_id dropped", "result": len(split_assignments), "action": "frozen"},
        {"check": "source_confounding", "method": "single external synthetic source", "result": "unknown", "action": "needs-human"},
        {"check": "test_not_used_to_choose_model", "method": "protocol", "result": True, "action": "assert"},
    ]
    (out_dir / "leakage-report.json").write_text(json.dumps(leakage_report, indent=2), encoding="utf-8")

    dv = dataset_version(cleaned_rows)
    manifest = {
        "data_version": dv,
        "split_protocol": "frozen patient-level sha256 bucket 70/15/15; never random per-row",
        "seed": seed,
        "config": {"keep_columns": list(KEEP_COLUMNS), "dropped_extras": True},
        "command": f"python scripts/prepare_ext_fedmml_ed_triage.py --raw {raw_csv} --out {out_dir} --seed {seed}",
        "environment": {"python": platform.python_version(), "pipeline_version": PIPELINE_VERSION},
        "model_versions": {},
        "pipeline_version": PIPELINE_VERSION,
        "raw_rows": raw_count,
        "cleaned_rows": len(cleaned_rows),
        "exact_duplicates_removed": exact_dups,
        "test_used_to_choose_model": False,
        "synthetic": True,
        "no_real_patient_data": True,
        "not_clinical_verified": True,
        "reviewed_by": "pending",
        "needs_human": True,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True, help="path to authorized local fedmml_ed_triage_dataset.csv")
    ap.add_argument("--out", required=True, help="output directory for cleaned non-clinical subset")
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    try:
        manifest = prepare(Path(args.raw), Path(args.out), seed=args.seed)
    except FileNotFoundError as e:
        print(str(e), flush=True)
        return 1
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
