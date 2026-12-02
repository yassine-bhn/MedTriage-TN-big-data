"""SYN-01 — synthetic triage conversations/cases. Seeded; no real patient data.

Pseudonymous subjects; no PII. Language mix Derja/French (synthetic strings;
not clinical truth). Output is for pipeline testing, NOT model training on
real patients. `candidate`; not clinically verified.
"""

from __future__ import annotations

import random
from typing import Any

SYN01_SCHEMA_ID = "metriage-tn/SYN-01/v1"

# Synthetic, non-PII phrasings (no real patient content). NOT a medical KB.
_SYMPTOMS = [
    "douleur au ventre", "mal au ventre", "stomach ache", "صداع", "headache",
    "fièvre", "fever", "toux", "cough", "fatigue", "douleur thoracique",
    "chest pain", "vertiges", "dizziness", "nausée", "nausea",
]
_SPECIALTIES = ["Gastroenterology", "Cardiology", "Neurology", "General medicine", "Pulmonology"]
_URGENCY = ["EMERGENCY", "URGENT", "ROUTINE"]
_LANGS = ["derja", "french", "mixed", "arabic"]

# Deterministic synthetic phrase table per symptom (not clinical advice).
_PHRASES = {
    "douleur au ventre": ["عندي وجع في المعدة", "j'ai mal au ventre", "stomach hurts"],
    "mal au ventre": ["عندي وجع في المعدة", "j'ai mal au ventre"],
    "stomach ache": ["stomach ache", "mal au ventre", "عندي وجع في المعدة"],
    "صداع": ["صداع", "j'ai mal à la tête", "headache"],
    "headache": ["headache", "mal à la tête", "صداع"],
    "fièvre": ["fièvre", "fever", "عندي سخانة"],
    "fever": ["fever", "fièvre", "عندي سخانة"],
    "toux": ["toux", "cough", "سعال"],
    "cough": ["cough", "toux", "سعال"],
    "fatigue": ["fatigue", "تعبان", "tired"],
    "douleur thoracique": ["douleur thoracique", "chest pain", "وجع في الصدر"],
    "chest pain": ["chest pain", "douleur thoracique", "وجع في الصدر"],
    "vertiges": ["vertiges", "dizziness", "دوار"],
    "dizziness": ["dizziness", "vertiges", "دوار"],
    "nausée": ["nausée", "nausea", "غثيان"],
    "nausea": ["nausea", "nausée", "غثيان"],
}


def generate_syn01(n: int = 50, seed: int = 0) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    out: list[dict[str, Any]] = []
    for i in range(n):
        symptom = rng.choice(_SYMPTOMS)
        phrases = _PHRASES.get(symptom, [symptom])
        lang = rng.choice(_LANGS)
        text = rng.choice(phrases)
        subject_id = f"syn01-subj-{seed}-{i:05d}"  # pseudonymous synthetic; no PII
        case_id = f"syn01-case-{seed}-{i:05d}"
        out.append({
            "schema_id": SYN01_SCHEMA_ID,
            "subject_id": subject_id,
            "case_id": case_id,
            "language": lang,
            "text": text,
            "symptoms": [symptom],
            "specialty_suggested": rng.choice(_SPECIALTIES),
            "urgency_suggested": rng.choice(_URGENCY),
            "synthetic": True,
            "no_real_patient_data": True,
        })
    return out
