"""Retraining + gated promotion (`ADR-0005`, `[[models]] §5`, `[[01-decisions]] §8`).

Big Data provides **data + gate**; `[[Clinical AI - ML]]` owns model choice/training/metrics.
Promotion ONLY through Sprint-6 gate. **No regression on under-triage + red-flag recall;
safety non-regression; metrics + 95% CI; calibration; reproducible; first promotion owner
(`needs-human`); clinical sign-off (`needs-human`); no `TBD`/`DEFAULT`.** Not clinical truth.

`lite` reference baseline retrainer is SYNTHETIC-ONLY + NOT clinical + NOT the production model;
it exists to prove reproducibility + the gate mechanics. Real retraining is `[[Clinical AI - ML]]`.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

from .batch import canonical, dataset_version

# Urgency severity order (higher = more urgent). Under-triage = predicted < truth.
SEVERITY = {"ROUTINE": 0, "URGENT": 1, "EMERGENCY": 2, "UNKNOWN": -1}
SAFETY_METRICS = ("under_triage_rate", "red_flag_recall")


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """95% CI for a proportion (Wilson). Returns (lo, hi); (nan,nan) if total==0."""
    if total == 0:
        return (float("nan"), float("nan"))
    p = successes / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    half = (z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total))) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def _sev(u: str | None) -> int:
    return SEVERITY.get((u or "UNKNOWN").upper(), -1)


def evaluate_metrics(predictions: list[dict[str, Any]]) -> dict[str, Any]:
    """predictions: [{'truth_urgency','pred_urgency','truth_red_flag','pred_red_flag'}, ...].

    Returns under_triage_rate + red_flag_recall + 95% CI + counts. NO clinical claim; synthetic ok.
    """
    n = len(predictions)
    under = sum(1 for p in predictions if _sev(p.get("pred_urgency")) < _sev(p.get("truth_urgency")))
    # red-flag recall: of truth red-flag cases, fraction predicted red-flag
    pos = [p for p in predictions if p.get("truth_red_flag")]
    tp = sum(1 for p in pos if p.get("pred_red_flag"))
    under_lo, under_hi = wilson_interval(under, n)
    rec_lo, rec_hi = wilson_interval(tp, len(pos))
    return {
        "n": n,
        "under_triage_rate": (under / n) if n else float("nan"),
        "under_triage_rate_ci95": [under_lo, under_hi],
        "under_triage_count": under,
        "red_flag_recall": (tp / len(pos)) if pos else float("nan"),
        "red_flag_recall_ci95": [rec_lo, rec_hi],
        "red_flag_positives": len(pos), "red_flag_true_positives": tp,
        "ci_method": "wilson_95",
        # calibration placeholder; real calibration (ECE/reliability) is `[[Clinical AI - ML]]`; not invented
        "calibration": None,
    }


@dataclass
class RetrainingManifest:
    data_version: str
    split_protocol: str
    seed: int
    config: dict[str, Any]
    command: str
    environment: dict[str, Any]
    model_versions: dict[str, str]
    pipeline_version: str
    synthetic: bool = True
    no_real_patient_data: bool = True
    # filled after eval
    metrics: dict[str, Any] = field(default_factory=dict)
    leakage_report: list[dict[str, Any]] = field(default_factory=list)
    notes: str = "reproducible; synthetic-only; not clinical; needs-human; not promoted"

    def to_dict(self) -> dict[str, Any]:
        return canonical_safe(self.__dict__)


def canonical_safe(obj: Any) -> Any:
    return json.loads(json.dumps(obj, sort_keys=True, default=str))


def build_manifest(*, data_version: str, split_protocol: str, seed: int, config: dict[str, Any],
                   command: str, environment: dict[str, Any], model_versions: dict[str, str],
                   pipeline_version: str, metrics: dict[str, Any] | None = None,
                   leakage_report: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    m = RetrainingManifest(data_version=data_version, split_protocol=split_protocol, seed=seed, config=config,
                           command=command, environment=environment, model_versions=model_versions,
                           pipeline_version=pipeline_version, metrics=metrics or {}, leakage_report=leakage_report or [])
    return m.to_dict()


# ---------------- `lite` reference baseline retrainer (SYNTHETIC; NOT clinical) ----------------
def run_retraining_lite(
    split: dict[str, list[dict[str, Any]]],
    *,
    seed: int = 0,
    model_name: str = "lite-majority-baseline",
    slot: str = "triage",
    pipeline_version: str = "metriage-data-0.1.0",
    command: str = "python -m metriage_data.retraining run_retraining_lite",
    environment: dict[str, Any] | None = None,
    data_version: str | None = None,
    leakage_report: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Train a trivial reproducible majority baseline on train; evaluate val+test.

    NOT a clinical model; NOT `[[Clinical AI - ML]]` output; synthetic-only; test NOT used to
    choose model; metrics + 95% CI; `needs-human`. Used to exercise the full cycle + gate.
    """
    train = split.get("train", [])
    validation = split.get("validation", [])
    test = split.get("test", [])
    env = environment or {"python": "3.11+", "package": "metriage-data", "mode": "lite"}
    dv = data_version or dataset_version([r for rows in split.values() for r in rows])

    def truth_urgency(r: dict[str, Any]) -> str:
        lab = r.get("label") or {}
        return (lab.get("urgency") or "UNKNOWN").upper()

    def truth_redflag(r: dict[str, Any]) -> bool:
        lab = r.get("label") or {}
        return bool(lab.get("red_flag"))

    # majority urgency on train + majority red_flag on train
    from collections import Counter
    u_counts = Counter(truth_urgency(r) for r in train)
    maj_urgency = u_counts.most_common(1)[0][0] if u_counts else "ROUTINE"
    rf_pos = sum(1 for r in train if truth_redflag(r))
    maj_redflag = rf_pos * 2 >= max(1, len(train))  # majority

    def predict(r: dict[str, Any]) -> dict[str, Any]:
        return {"pred_urgency": maj_urgency, "pred_red_flag": maj_redflag}

    def eval_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
        preds = [{**predict(r), "truth_urgency": truth_urgency(r), "truth_red_flag": truth_redflag(r)} for r in rows]
        return evaluate_metrics(preds)

    val_metrics = eval_rows(validation)
    test_metrics = eval_rows(test)  # test NOT used to choose model; reported for evidence only

    candidate_version = f"{model_name}-syn-{dv[:12]}"
    model_versions = {slot: candidate_version}
    manifest = build_manifest(
        data_version=dv, split_protocol="frozen patient/source/cluster; never random image-level on near-dups",
        seed=seed, config={"model": model_name, "slot": slot, "kind": "majority-baseline", "synthetic": True},
        command=command, environment=env, model_versions=model_versions, pipeline_version=pipeline_version,
        metrics={"validation": val_metrics, "test": test_metrics}, leakage_report=leakage_report or [],
    )
    return {
        "candidate": {"slot": slot, "model_name": model_name, "version": candidate_version, "model_versions": model_versions},
        "metrics": {"validation": val_metrics, "test": test_metrics},
        "manifest": manifest,
        "synthetic": True, "no_real_patient_data": True, "clinical": False,
        "test_used_to_choose_model": False,
        "needs_human": True, "note": "synthetic reference baseline; NOT clinical; real model `[[Clinical AI - ML]]`; not promoted",
    }


# ---------------- gated promotion (ADR-0005) ----------------
@dataclass
class GateCheck:
    check_name: str
    passed: bool
    detail: str


def _has_tbd_or_default(obj: Any) -> bool:
    s = canonical(obj).upper()
    return bool(re.search(r"\b(TBD|DEFAULT)\b", s))


def evaluate_gate(
    candidate_metrics: dict[str, Any],
    champion_metrics: dict[str, Any] | None,
    *,
    candidate_manifest: dict[str, Any] | None = None,
    safety_non_regression: bool = True,
    ci_green: bool = True,
    reviewed: bool = False,
    no_pii: bool = True,
    licence_recorded: bool = False,
    reproducible: bool = True,
    clinical_signoff: bool = False,
    owner_approved: bool = False,
    champion_version: str | None = None,
) -> dict[str, Any]:
    """ADR-0005 gate. Returns checks + promote decision. `needs_human` always surfaced.

    Safety non-regression: candidate under-triage <= champion AND red-flag recall >= champion.
    With no champion (first promotion), safety baselines must still be present + owner approves.
    """
    checks: list[GateCheck] = []

    cand_under = candidate_metrics.get("under_triage_rate")
    cand_recall = candidate_metrics.get("red_flag_recall")
    checks.append(GateCheck("safety_metrics_present",
                            isinstance(cand_under, (int, float)) and isinstance(cand_recall, (int, float))
                            and not math.isnan(cand_under) and not math.isnan(cand_recall),
                            f"under_triage={cand_under} red_flag_recall={cand_recall}"))
    checks.append(GateCheck("metrics_with_95_ci",
                            _ci_present(candidate_metrics, "under_triage_rate_ci95") and _ci_present(candidate_metrics, "red_flag_recall_ci95"),
                            "95% CI present for headline safety metrics"))
    # calibration no worse: require calibration actually recorded; check ECE regression if both numeric
    cand_cal = candidate_metrics.get("calibration")
    champ_cal = champion_metrics.get("calibration") if champion_metrics else None
    cal_ok = cand_cal is not None
    cal_detail = "calibration recorded" if cal_ok else "calibration missing (`[[Clinical AI - ML]]` / `needs-human`)"
    if isinstance(cand_cal, dict) and isinstance(champ_cal, dict):
        cand_ece, champ_ece = cand_cal.get("ece"), champ_cal.get("ece")
        if isinstance(cand_ece, (int, float)) and isinstance(champ_ece, (int, float)):
            cal_ok = cand_ece <= champ_ece + 1e-9
            cal_detail = f"cand_ece={cand_ece} <= champion_ece={champ_ece}"
    checks.append(GateCheck("calibration_recorded", cal_ok, cal_detail))

    if champion_metrics:
        ch_under = champion_metrics.get("under_triage_rate", math.inf)
        ch_recall = champion_metrics.get("red_flag_recall", -math.inf)
        no_reg_under = isinstance(cand_under, (int, float)) and cand_under <= ch_under + 1e-9
        no_reg_recall = isinstance(cand_recall, (int, float)) and cand_recall + 1e-9 >= ch_recall
        checks.append(GateCheck("no_regression_under_triage", no_reg_under, f"cand={cand_under} <= champion={ch_under}"))
        checks.append(GateCheck("no_regression_red_flag_recall", no_reg_recall, f"cand={cand_recall} >= champion={ch_recall}"))
    else:
        checks.append(GateCheck("no_regression_under_triage", True, "no champion; baseline recorded; `needs-human`"))
        checks.append(GateCheck("no_regression_red_flag_recall", True, "no champion; baseline recorded; `needs-human`"))

    checks.append(GateCheck("safety_non_regression", safety_non_regression, "no safety regression"))
    checks.append(GateCheck("reproducible", reproducible and _reproducible(candidate_manifest), "data version+config+seed+command+env; recorded"))
    checks.append(GateCheck("no_tbd_or_default", not _has_tbd_or_default(candidate_manifest or {}), "no TBD/DEFAULT in required fields; licence blocked if unclear"))
    checks.append(GateCheck("ci_green", ci_green, "CI green; not verified by this function; `needs-human`"))
    checks.append(GateCheck("review", reviewed, ">=1 review; `needs-human`"))
    checks.append(GateCheck("no_pii", no_pii, "no secrets/PII; no real patient data"))
    checks.append(GateCheck("licence_recorded", licence_recorded, "licence+attribution recorded (S0-11); blocked if unclear; `needs-human`"))
    checks.append(GateCheck("clinical_signoff", clinical_signoff, "clinical sign-off `needs-human`; not verified"))

    all_mechanical = all(c.passed for c in checks)
    promote = all_mechanical and owner_approved  # first promotion needs owner; `needs-human`

    return {
        "gate": "ADR-0005",
        "checks": [{"check_name": c.check_name, "passed": c.passed, "detail": c.detail} for c in checks],
        "mechanical_checks_passed": all_mechanical,
        "owner_approved": owner_approved,
        "first_promotion_owner_required": True,
        "promote": promote,
        "decision": "promote" if promote else "reject",
        "needs_human": not promote or not clinical_signoff or not licence_recorded or not owner_approved,
        "champion_version": champion_version,
        "not_verified": True,
    }


def _ci_present(metrics: dict[str, Any], key: str) -> bool:
    ci = metrics.get(key)
    return isinstance(ci, (list, tuple)) and len(ci) == 2 and all(isinstance(x, (int, float)) for x in ci)


def _reproducible(manifest: dict[str, Any] | None) -> bool:
    if not manifest:
        return False
    need = ["data_version", "config", "seed", "command", "environment", "model_versions", "pipeline_version"]
    return all(manifest.get(k) not in (None, "", {}, []) for k in need)


def append_promotion_log(log_path: str | Path, entry: dict[str, Any]) -> None:
    """`[[models]] §5` promotion log. rejected kept. no PII."""
    p = Path(log_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True, ensure_ascii=False, default=str) + "\n")


def load_promotion_log(log_path: str | Path) -> list[dict[str, Any]]:
    p = Path(log_path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text().splitlines() if line.strip()]


def g3_status(log_path: str | Path) -> dict[str, Any]:
    """G3 needs >=1 promoted + >=1 rejected. `needs-human`."""
    log = load_promotion_log(log_path)
    promoted = sum(1 for e in log if e.get("decision") == "promote" or e.get("promoted"))
    rejected = sum(1 for e in log if e.get("decision") == "reject" or e.get("promoted") is False)
    return {"promoted": promoted, "rejected": rejected, "g3_met": promoted >= 1 and rejected >= 1,
            "needs_human": True, "note": "G3 `needs-human`; first promotion owner; not verified"}
