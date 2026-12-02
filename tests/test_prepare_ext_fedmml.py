"""TDD tests for scripts/prepare_ext_fedmml_ed_triage.py (using temp synthetic CSV fixtures only)."""

import csv
import json
import subprocess
import sys
from pathlib import Path
import pytest

BD = Path(__file__).resolve().parent.parent
SCRIPT = BD / "scripts" / "prepare_ext_fedmml_ed_triage.py"


def _write_synthetic_csv(path: Path) -> None:
    fields = [
        "encounter_id", "patient_id", "site_id", "country", "age", "sex",
        "arrival_timestamp", "chief_complaint", "clinical_notes",
        "systolic_bp", "heart_rate", "wbc", "esi_level",
    ]
    rows = [
        ["ENC1", "PAT001", "1", "Denmark", "45", "M", "2022-01-01 10:00:00", "Chest discomfort", "Synthetic note 1", "130", "88", "7.1", "2"],
        ["ENC2", "PAT001", "1", "Denmark", "45", "M", "2022-01-02 11:00:00", "Mild cough", "Synthetic note 2", "120", "76", "6.8", "4"],
        # exact duplicate of ENC2 content for another encounter of PAT001 -> deduped
        ["ENC3", "PAT001", "1", "Denmark", "45", "M", "2022-01-03 12:00:00", "Mild cough", "Synthetic note 2", "122", "74", "6.9", "4"],
        ["ENC4", "PAT002", "2", "Turkey", "60", "F", "2022-02-01 09:00:00", "Shortness of breath", "Synthetic note 3", "150", "105", "11.0", "1"],
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)


def test_prepare_fails_loudly_when_raw_missing(tmp_path):
    assert SCRIPT.exists()
    r = subprocess.run(
        [sys.executable, str(SCRIPT), "--raw", str(tmp_path / "missing.csv"), "--out", str(tmp_path / "out")],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        capture_output=True,
        text=True,
    )
    assert r.returncode != 0


def test_prepare_drops_extras_splits_by_patient_and_dedups(tmp_path):
    raw_csv = tmp_path / "fedmml_syn.csv"
    out_dir = tmp_path / "processed"
    _write_synthetic_csv(raw_csv)

    subprocess.run(
        [sys.executable, str(SCRIPT), "--raw", str(raw_csv), "--out", str(out_dir), "--seed", "7"],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
        text=True,
    )

    cleaned_csv = out_dir / "cleaned.csv"
    assert cleaned_csv.exists()
    assert (out_dir / "cleaned.parquet").exists()
    assert (out_dir / "split_assignments.csv").exists()
    assert (out_dir / "leakage-report.json").exists()
    assert (out_dir / "manifest.json").exists()

    with cleaned_csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 3  # 4 raw rows minus 1 exact duplicate
    cols = set(rows[0].keys())
    assert {"chief_complaint", "clinical_notes", "esi_level", "language", "synthetic", "no_real_patient_data", "license", "source_id", "split"} == cols
    for dropped in ("patient_id", "encounter_id", "site_id", "country", "age", "sex", "systolic_bp", "wbc"):
        assert dropped not in cols

    # PAT001 rows must share identical split (no patient split leakage)
    pat1_splits = {r["split"] for r in rows if r["chief_complaint"] in ("Chest discomfort", "Mild cough")}
    assert len(pat1_splits) == 1

    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["synthetic"] is True
    assert manifest["no_real_patient_data"] is True
    assert manifest["not_clinical_verified"] is True
    assert manifest["reviewed_by"] == "pending"
    assert manifest["test_used_to_choose_model"] is False
