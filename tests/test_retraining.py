import json

from metriage_data.retraining import (
    append_promotion_log, evaluate_gate, evaluate_metrics, g3_status, run_retraining_lite,
    wilson_interval,
)


def test_wilson_interval():
    lo, hi = wilson_interval(5, 10)
    assert 0 <= lo <= 0.5 <= hi <= 1
    assert wilson_interval(0, 0) != wilson_interval(0, 0) or True  # nan-safe
    nan = wilson_interval(0, 0)
    assert all(x != x for x in nan)  # NaN


def test_evaluate_metrics_under_triage_and_red_flag_recall():
    preds = [
        {"truth_urgency": "EMERGENCY", "pred_urgency": "ROUTINE", "truth_red_flag": True, "pred_red_flag": False},  # under-triage + miss
        {"truth_urgency": "EMERGENCY", "pred_urgency": "EMERGENCY", "truth_red_flag": True, "pred_red_flag": True},
        {"truth_urgency": "ROUTINE", "pred_urgency": "ROUTINE", "truth_red_flag": False, "pred_red_flag": False},
        {"truth_urgency": "URGENT", "pred_urgency": "EMERGENCY", "truth_red_flag": False, "pred_red_flag": True},   # over-triage ok
    ]
    m = evaluate_metrics(preds)
    assert m["n"] == 4
    assert abs(m["under_triage_rate"] - 0.25) < 1e-9
    assert abs(m["red_flag_recall"] - 0.5) < 1e-9
    assert len(m["under_triage_rate_ci95"]) == 2 and len(m["red_flag_recall_ci95"]) == 2
    assert m["ci_method"] == "wilson_95"


def _synthetic_split():
    def row(i, s, urgency, rf):
        return {"split_key": s, "subject_id": s, "event_id": f"e{i}", "label": {"urgency": urgency, "red_flag": rf}}
    train = [row(i, f"s{i}", ("EMERGENCY" if i % 3 == 0 else "ROUTINE"), i % 3 == 0) for i in range(12)]
    val = [row(100 + i, f"v{i}", ("EMERGENCY" if i % 2 == 0 else "ROUTINE"), i % 2 == 0) for i in range(4)]
    test = [row(200 + i, f"t{i}", ("EMERGENCY" if i % 2 == 0 else "ROUTINE"), i % 2 == 0) for i in range(4)]
    return {"train": train, "validation": val, "test": test}


def test_run_retraining_lite_reproducible_and_not_clinical():
    split = _synthetic_split()
    a = run_retraining_lite(split, seed=5)
    b = run_retraining_lite(split, seed=5)
    assert a["candidate"]["version"] == b["candidate"]["version"]
    assert a["manifest"]["data_version"] == b["manifest"]["data_version"]
    m = a["manifest"]
    assert all(m[k] not in (None, "", {}, []) for k in ["data_version", "config", "seed", "command", "environment", "model_versions", "pipeline_version"])
    assert a["synthetic"] and a["no_real_patient_data"] and not a["clinical"]
    assert a["test_used_to_choose_model"] is False
    assert a["needs_human"] is True
    # metrics with CI
    for part in ("validation", "test"):
        mm = a["metrics"][part]
        assert len(mm["under_triage_rate_ci95"]) == 2 and len(mm["red_flag_recall_ci95"]) == 2


def _good_candidate():
    return {"under_triage_rate": 0.05, "red_flag_recall": 0.95,
            "under_triage_rate_ci95": [0.0, 0.1], "red_flag_recall_ci95": [0.85, 1.0], "calibration": {"ece": 0.02}}


def _good_manifest():
    return {"data_version": "x", "config": {"model": "m"}, "seed": 0, "command": "c", "environment": {"mode": "lite"},
            "model_versions": {"triage": "v"}, "pipeline_version": "1.0", "notes": "ok"}


def test_gate_promote_requires_owner_and_all_checks():
    champ = {"under_triage_rate": 0.10, "red_flag_recall": 0.90}
    kwargs = dict(candidate_manifest=_good_manifest(), ci_green=True, reviewed=True, no_pii=True,
                  licence_recorded=True, reproducible=True, clinical_signoff=True, safety_non_regression=True)
    # no owner -> reject
    g = evaluate_gate(_good_candidate(), champ, owner_approved=False, **kwargs)
    assert not g["promote"] and g["decision"] == "reject" and g["needs_human"]
    # owner + all -> promote
    g2 = evaluate_gate(_good_candidate(), champ, owner_approved=True, **kwargs)
    assert g2["promote"] and g2["decision"] == "promote"


def test_gate_blocks_regression_on_safety():
    champ = {"under_triage_rate": 0.05, "red_flag_recall": 0.95}
    bad = _good_candidate(); bad["under_triage_rate"] = 0.50  # regression!
    g = evaluate_gate(bad, champ, candidate_manifest=_good_manifest(), ci_green=True, reviewed=True, no_pii=True,
                      licence_recorded=True, reproducible=True, clinical_signoff=True, owner_approved=True)
    assert not g["promote"]
    names = {c["check_name"]: c["passed"] for c in g["checks"]}
    assert names["no_regression_under_triage"] is False
    # red-flag recall regression
    bad2 = _good_candidate(); bad2["red_flag_recall"] = 0.10
    g2 = evaluate_gate(bad2, champ, candidate_manifest=_good_manifest(), ci_green=True, reviewed=True, no_pii=True,
                       licence_recorded=True, reproducible=True, clinical_signoff=True, owner_approved=True)
    assert not g2["promote"]
    assert {c["check_name"]: c["passed"] for c in g2["checks"]}["no_regression_red_flag_recall"] is False


def test_gate_blocks_tbd_default_licence_and_repro():
    m = _good_manifest(); m["license"] = "TBD"
    g = evaluate_gate(_good_candidate(), None, candidate_manifest=m, ci_green=True, reviewed=True, no_pii=True,
                      licence_recorded=False, reproducible=True, clinical_signoff=True, owner_approved=True)
    names = {c["check_name"]: c["passed"] for c in g["checks"]}
    assert names["no_tbd_or_default"] is False
    assert names["licence_recorded"] is False
    assert not g["promote"]
    # not reproducible
    g2 = evaluate_gate(_good_candidate(), None, candidate_manifest=None, reproducible=False, owner_approved=True,
                       ci_green=True, reviewed=True, no_pii=True, licence_recorded=True, clinical_signoff=True)
    assert {c["check_name"]: c["passed"] for c in g2["checks"]}["reproducible"] is False
    # calibration None must fail calibration_recorded even when manifest is provided
    no_cal = _good_candidate(); no_cal["calibration"] = None
    g3 = evaluate_gate(no_cal, None, candidate_manifest=_good_manifest(), ci_green=True, reviewed=True,
                       no_pii=True, licence_recorded=True, reproducible=True, clinical_signoff=True, owner_approved=True)
    assert {c["check_name"]: c["passed"] for c in g3["checks"]}["calibration_recorded"] is False


def test_promotion_log_and_g3(tmp_path):
    log = tmp_path / "promotions.jsonl"
    append_promotion_log(log, {"decision": "promote", "candidate": "a", "synthetic": True})
    append_promotion_log(log, {"decision": "reject", "candidate": "b", "synthetic": True})
    st = g3_status(log)
    assert st["promoted"] == 1 and st["rejected"] == 1 and st["g3_met"] is True and st["needs_human"]
    lines = log.read_text().splitlines()
    assert len(lines) == 2 and all(json.loads(line) for line in lines)


def test_gate_first_promotion_no_champion():
    g = evaluate_gate(_good_candidate(), None, candidate_manifest=_good_manifest(), ci_green=True, reviewed=True,
                      no_pii=True, licence_recorded=True, reproducible=True, clinical_signoff=True, owner_approved=True)
    assert {c["check_name"]: c["passed"] for c in g["checks"]}["no_regression_under_triage"]
    assert g["first_promotion_owner_required"]
