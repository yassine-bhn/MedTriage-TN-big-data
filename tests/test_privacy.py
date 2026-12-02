from metriage_data.privacy import assert_no_pii, find_pii


def test_clean_event_ok():
    ev = {"event_type": "FUSION_RESULT", "subject_id": "pseudo-1", "case_id": "c1",
          "model_name": "m", "schema_version": "1.0", "model_versions": {"imaging": "v1"},
          "imaging_findings": [], "under_triage_rate": 0.1, "pipeline_version": "1.0"}
    assert find_pii(ev) == []
    assert_no_pii(ev)


def test_pii_keys_flagged():
    for k in ["name", "first_name", "last_name", "email", "phone", "address", "dob", "patient_name",
              "doctor_name", "patient_id", "mrn", "raw_audio", "audio", "patient_image", "dicom",
              "password", "secret", "api_key", "token", "ssn", "national_id"]:
        assert find_pii({k: "x"}), k


def test_pii_values_flagged():
    assert find_pii({"x": "a@b.com"})
    assert find_pii({"x": "+21699123456"})
    assert find_pii({"x": "call 99123456"})


def test_pseudonymous_ids_ok():
    for k in ["subject_id", "case_id", "doctor_id", "event_id", "source_id", "pipeline_version"]:
        assert find_pii({k: "opaque-123"}) == [], k


def test_model_name_not_pii():
    assert find_pii({"model_name": "x", "schema_name": "y", "event_type": "FUSION_RESULT"}) == []


def test_no_real_patient_data_assumption():
    # synthetic generator output must screen clean
    from metriage_data.synthetic import generate_syn02
    assert find_pii(generate_syn02(5, seed=1)) == []


def test_uuid_in_rowkey_not_flagged_as_phone_while_real_phone_caught():
    rk = "syn02-case-7-00009#2026-01-01T00:01:30Z#113db17d-30cb-c97d-0fef-792866836886"
    assert find_pii({"rowkey": rk}) == []
    assert find_pii({"rowkey": "case-1#+21699123456"})


def test_check_no_pii_strict_models_registry_catches_secret(tmp_path):
    import subprocess, sys
    from pathlib import Path

    bd = Path(__file__).resolve().parent.parent
    reg_dir = tmp_path / "models" / "registry"
    reg_dir.mkdir(parents=True)
    # Non-JSON markdown/yaml note inside models/registry with secret pattern must fail strict check
    (reg_dir / "leak.md").write_text("token: ghp_1234567890abcdefghij1234567890\n", encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(bd / "scripts/check_no_pii.py"), str(tmp_path)],
        cwd=bd,
        env={"PYTHONPATH": str(bd), "PATH": __import__("os").environ["PATH"]},
        capture_output=True,
        text=True,
    )
    assert r.returncode == 1
