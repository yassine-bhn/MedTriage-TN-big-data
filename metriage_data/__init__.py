"""MedTriage-TN Big Data package (`metriage_data`).

Data platform + governance + retraining loop. **No real patient data. No PII.**
Synthetic-only. Doctor-in-loop. Not a medical device; never a diagnosis.
Outputs are findings/labels *for the doctor to review*.
See `[[01-decisions]]`, `[[Big Data]]`, `ADR-0005`, `ADR-0006`.
"""

__version__ = "0.1.0"

SCHEMA_VERSION = "1.0"

# Event types (frozen contract v1). See schemas/events/.
EVENT_FUSION_RESULT = "FUSION_RESULT"
EVENT_DOCTOR_VALIDATED = "DOCTOR_VALIDATED"

# Source-of-truth boundary reaffirmations (not clinical claims).
SAFETY_HEADLINE_METRICS = ("under_triage_rate", "red_flag_recall")

WORDING_OK = (
    "possible causes to discuss with a doctor",
    "findings for the doctor to review",
)
