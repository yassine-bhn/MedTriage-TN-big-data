"""TDD tests for ADR-0005 calibration regression, SYN-01 schema validation, and CLI scripts."""

import json
import subprocess
import sys
from pathlib import Path

import jsonschema

from metriage_data.retraining import evaluate_gate
from metriage_data.synthetic import generate_syn01

BD = Path(__file__).resolve().parent.parent


def _manifest(**overrides):
    m = {
        "data_version": "abc123",
        "config": {"model": "m"},
        "seed": 7,
        "command": "cmd",
        "environment": {"mode": "lite"},
        "model_versions": {"imaging": "v1"},
        "pipeline_version": "0.1.0",
        "notes": "reproducible baseline",
    }
    m.update(overrides)
    return m


def test_gate_blocks_calibration_ece_regression_and_word_boundary_tbd():
    cand = {
        "under_triage_rate": 0.05,
        "red_flag_recall": 0.95,
        "under_triage_rate_ci95": [0.0, 0.1],
        "red_flag_recall_ci95": [0.85, 1.0],
        "calibration": {"ece": 0.12},
    }
    champ = {"under_triage_rate": 0.05, "red_flag_recall": 0.95, "calibration": {"ece": 0.03}}
    g = evaluate_gate(
        cand,
        champ,
        candidate_manifest=_manifest(notes="defaulted_fallback_not_token"),
        ci_green=True,
        reviewed=True,
        no_pii=True,
        licence_recorded=True,
        reproducible=True,
        clinical_signoff=True,
        owner_approved=True,
    )
    checks = {c["check_name"]: c["passed"] for c in g["checks"]}
    assert checks["calibration_recorded"] is False
    assert checks["no_tbd_or_default"] is True
    assert g["promote"] is False


def test_syn01_records_match_json_schema():
    schema = json.loads((BD / "schemas" / "synthetic" / "SYN-01.schema.json").read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    for row in generate_syn01(10, seed=3):
        validator.validate(row)


def test_syn01_and_syn02_clis_idempotent_overwrite(tmp_path):
    syn1_out = tmp_path / "syn01.json"
    subprocess.run(
        [sys.executable, str(BD / "scripts/gen_syn01.py"), "--n", "5", "--seed", "7", "--out", str(syn1_out)],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    assert len(json.loads(syn1_out.read_text(encoding="utf-8"))) == 5

    syn2_out = tmp_path / "syn02.jsonl"
    syn2_meta = tmp_path / "syn02.meta.json"
    for _ in range(2):
        subprocess.run(
            [
                sys.executable, str(BD / "scripts/gen_syn02.py"),
                "--n", "4", "--seed", "7", "--out", str(syn2_out), "--meta-out", str(syn2_meta),
            ],
            cwd=BD,
            env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
            check=True,
            capture_output=True,
        )
    syn2_schema = json.loads((BD / "schemas" / "synthetic" / "SYN-02.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(syn2_schema).validate(json.loads(syn2_meta.read_text(encoding="utf-8")))
    first_count = len([l for l in syn2_out.read_text(encoding="utf-8").splitlines() if l.strip()])

    prod_out = tmp_path / "prod.jsonl"
    for _ in range(2):
        subprocess.run(
            [sys.executable, str(BD / "pipelines/streaming/syn02_producer.py"), "--n", "4", "--seed", "7", "--out", str(prod_out)],
            cwd=BD,
            env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
            check=True,
            capture_output=True,
        )
    prod_count = len([l for l in prod_out.read_text(encoding="utf-8").splitlines() if l.strip()])
    assert first_count == prod_count and first_count <= 8


def test_retrain_and_gate_accepts_day_and_slot(tmp_path):
    e2e = tmp_path / "e2e"
    subprocess.run(
        [sys.executable, str(BD / "pipelines/streaming/run_streaming_lite.py"), "--out", str(e2e), "--n", "12", "--seed", "7"],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, str(BD / "pipelines/batch/build_retraining_dataset.py"), "--warehouse", str(e2e / "warehouse"), "--out", str(e2e / "retraining"), "--seed", "7"],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    models = tmp_path / "models"
    subprocess.run(
        [
            sys.executable,
            str(BD / "pipelines/retraining/retrain_and_gate.py"),
            "--retraining", str(e2e / "retraining"),
            "--out", str(models),
            "--seed", "7",
            "--day", "2026-12-01",
            "--slot", "triage_router",
        ],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    mv = json.loads((models / "registry" / "model_versions.json").read_text(encoding="utf-8"))
    assert mv["history"][0]["day"] == "2026-12-01"
    assert mv["history"][0]["slot"] == "triage_router"
