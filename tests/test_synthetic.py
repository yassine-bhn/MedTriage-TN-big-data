from metriage_data.privacy import find_pii
from metriage_data.synthetic import generate_syn01, generate_syn02


def test_syn01_seeded_reproducible_no_pii():
    a = generate_syn01(10, seed=42)
    b = generate_syn01(10, seed=42)
    assert a == b
    assert len(a) == 10
    assert find_pii(a) == []
    assert all(r["synthetic"] and r["no_real_patient_data"] for r in a)


def test_syn02_seeded_reproducible_no_pii():
    a = generate_syn02(8, seed=11)
    b = generate_syn02(8, seed=11)
    assert a == b
    assert find_pii(a) == []
    types = {e["event_type"] for e in a}
    assert types <= {"FUSION_RESULT", "DOCTOR_VALIDATED"}
    assert any(e["event_type"] == "FUSION_RESULT" for e in a)


def test_syn02_validated_pool():
    ev = generate_syn02(20, seed=5)
    validated = [e for e in ev if e["event_type"] == "DOCTOR_VALIDATED"]
    assert validated, "expected some VALIDATED for retraining pool"
    assert all(v["validation_state"] == "VALIDATED" and v["validated"] for v in validated)
    # pseudonymous doctor; no real name
    assert all(v["doctor_id"].startswith("syn02-doctor-") for v in validated)


def test_syn02_corrections_present_sometimes():
    ev = generate_syn02(50, seed=9, correction_fraction=0.5)
    validated = [e for e in ev if e["event_type"] == "DOCTOR_VALIDATED"]
    assert any(v["corrections"] for v in validated)
