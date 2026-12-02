"""One complete synthetic retraining cycle incl. gate (M3) in `lite`. No services. No PII. Not clinical."""

import json
import subprocess
import sys
from pathlib import Path

import jsonschema

BD = Path(__file__).resolve().parent.parent


def _run(mod_args, env_root):
    return subprocess.run([sys.executable, *mod_args], cwd=BD, env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
                          capture_output=True, text=True, check=True)


def test_full_lite_cycle(tmp_path):
    data = tmp_path / "e2e"
    # 1 streaming: SYN-02 -> warehouse + hbase
    _run([str(BD / "pipelines/streaming/run_streaming_lite.py"), "--out", str(data), "--n", "25", "--seed", "7"], tmp_path)
    assert (data / "warehouse" / "fusion_result").exists()
    assert (data / "hbase" / "predictions.jsonl").exists()
    assert (data / "hbase" / "feedback.jsonl").exists()
    # 2 batch retraining dataset
    _run([str(BD / "pipelines/batch/build_retraining_dataset.py"), "--warehouse", str(data / "warehouse"),
          "--out", str(data / "retraining"), "--seed", "7"], tmp_path)
    rt = data / "retraining"
    assert (rt / "manifest.json").exists() and (rt / "leakage_log.json").exists()
    manifest = json.loads((rt / "manifest.json").read_text())
    manifest_schema = json.loads((BD / "schemas/retraining/retraining-manifest.schema.json").read_text())
    jsonschema.Draft202012Validator(manifest_schema).validate(manifest)
    assert manifest["reproducible"] and manifest["no_real_patient_data"] and manifest["synthetic"]
    assert manifest["test_used_to_choose_model"] is False
    # leakage log has required checks
    leak = json.loads((rt / "leakage_log.json").read_text())
    names = {c["check"] for c in leak}
    assert {"exact_duplicates", "near_duplicates", "split_protocol", "source_confounding", "test_not_used_to_choose_model"} <= names
    # 3 retraining + gate
    models = tmp_path / "models"
    _run([str(BD / "pipelines/retraining/retrain_and_gate.py"), "--retraining", str(rt), "--out", str(models), "--seed", "7"], tmp_path)
    assert (models / "registry" / "promotions.jsonl").exists()
    assert (models / "registry" / "model_versions.json").exists()
    assert (models / "last_cycle.json").exists()
    summary = json.loads((models / "last_cycle.json").read_text())
    assert summary["not_verified"] and summary["needs_human"] and summary["synthetic"]
    assert summary["gate"]["gate"] == "ADR-0005"
    assert summary["gate"]["first_promotion_owner_required"]
    # not promoted without owner+clinical+licence
    assert summary["gate"]["promote"] is False
    # no PII in outputs (run actual check_no_pii.py across BOTH data and models!)
    for p in (data).rglob("*.jsonl"):
        txt = p.read_text(encoding="utf-8", errors="ignore").lower()
        assert "email" not in txt and "patient_name" not in txt and "raw_audio" not in txt
    pii_res = subprocess.run(
        [sys.executable, str(BD / "scripts/check_no_pii.py"), str(data), str(models)],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        capture_output=True,
        text=True,
    )
    assert pii_res.returncode == 0, pii_res.stderr


def test_no_pii_screening_script(tmp_path):
    r = subprocess.run([sys.executable, str(BD / "scripts/check_no_pii.py"), str(tmp_path)],
                       env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]}, capture_output=True, text=True)
    assert r.returncode == 0
