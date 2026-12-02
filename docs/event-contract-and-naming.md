# Frozen Event Contract v1 & Professional Naming Inventory (`proposal`)

> **Precedence:** `[[01-decisions]]` wins. `vision/` unchanged. Nothing `verified`. Not a medical device; never a diagnosis; not legal advice.

## 1. Professional Naming Rules

- **Machine fields / columns / JSON keys / dataset & registry keys:** `snake_case` only; no `camelCase` in contracts; no spaces.
- **Event types:** `UPPER_SNAKE_CASE` (`FUSION_RESULT`, `DOCTOR_VALIDATED`).
- **No synonyms:**
  - Use pseudonymous `subject_id` (never `patient_id`, `user_id`, `member_id`).
  - Use `validation_state` / `reviewed_by` (never mix `review`, `validation`, `approval`).
  - Use `model_version`, `schema_version`, `event_type` (never `modelVersion`, `schemaVersion`, `eventType`).
- **Frozen names (never rename):** `schema_version="1.0"`, `FUSION_RESULT`, `DOCTOR_VALIDATED`, `subject_id`, `case_id`, `source`, `model_versions`, `pipeline_version`, `correlation_id`, `imaging`, `EMERGENCY`, `URGENT`, `ROUTINE`, `UNKNOWN`, `DOCTOR_REVIEW`, `VALIDATED`, `SAMU 190`, `SYN-01`, `SYN-02`, `ADR-0005`.
- **Forbidden PII/media keys:** `patient_id`, `mrn`, `email`, `phone`, `name`, `address`, `dob`, `raw_audio`, `patient_image`, `dicom`, `secret`, `token`, `api_key`.

## 2. Frozen Event Contract v1 (`schemas/events/*.schema.json`)

- **Schema version:** `"1.0"` (JSON Schema Draft 2020-12; validated by `metriage_data.events.validate_event` + `assert_no_pii`).
- **Transport:** `[[Development]]` transactional outbox → Kafka (never app → Kafka direct); Big Data consumes idempotently on `event_id`; invalid events go to `rejected` / DLQ (`no silent drop`).
- **Proposed topics (`DEFAULT`, requires Development + Clinical Safety sign-off):** `metriage.fusion_result.v1`, `metriage.doctor_validated.v1`, `metriage.rejected.v1`, `metriage.dlq.v1`.

### Envelope (required for both events)

`schema_version`, `event_id`, `event_type`, `emitted_at` (RFC3339 UTC), `subject_id` (pseudonymous), `case_id` (opaque), `source`, `model_versions` (`slot -> version`), `pipeline_version`, optional `correlation_id`.

### `FUSION_RESULT`

- **Required:** `event_type="FUSION_RESULT"`, `urgency` (`EMERGENCY|URGENT|ROUTINE|UNKNOWN`), `red_flag` (deterministic YAML rule fired; no ML override), `confidence` (`0..1`), `partial` (boolean; partial results valid).
- **Optional:** `red_flag_rules_fired`, `specialty` (suggested; fallback `General medicine`), `possible_conditions`, `symptoms`, `imaging_findings`, `calibration`, `emergency`, `emergency_number` (default `"190"`, **SAMU 190** configurable clinician-confirmed), `wording` (`possible causes to discuss with a doctor` | `findings for the doctor to review`).

### `DOCTOR_VALIDATED`

- **Required:** `event_type="DOCTOR_VALIDATED"`, `validated=true`, `doctor_id` (pseudonymous), `final_label` (clinician-verified; not invented), `validation_state="VALIDATED"` (`DOCTOR_REVIEW → VALIDATED`).
- **Optional:** `original_prediction`, `corrections`, `signature` (opaque token; not a real signature/PII), `reviewed_at`.
- **Retraining rule:** Only `VALIDATED` events enter the retraining pool; never raw/unvalidated ML predictions alone.
