# Data Cleaning & Quality Gates (`proposal`)

> **Precedence:** `[[01-decisions]]` wins. Implemented in `metriage_data.streaming`, `metriage_data.batch`, `metriage_data.privacy`, and `metriage_data.governance.warehouse.evaluate_cleaning_batch`. **Nothing `verified`; not legal advice.**

## Cleaning Rules

- **Privacy minimization at ingest:** `assert_no_pii` + `validate_event` run before landing/staging; raw PII keys (`patient_id`, `mrn`, `email`, `phone`, `name`, `address`, `dob`, `raw_audio`, `patient_image`, `dicom`, `secret`, `token`, `api_key`) are rejected before persistence.
- **Staging-only transformations:** cleaning happens in `stg_*`; `raw` stays immutable; no business-logic discard on ingest.
- **Idempotency & re-run safety:** deduplicated deterministically on `event_id`; `frozen_split` and `dataset_version` produce identical outputs for identical inputs and `seed`.
- **Event time vs processing time:** `emitted_at` (event time, RFC3339 UTC) is authoritative for ordering and windowing; `ingested_at` (processing time) is recorded only for freshness/latency; late or out-of-order events are sorted by `emitted_at`, not silently dropped.
- **No silent drops:** every invalid or PII-failing row is routed to `data/rejected` / DLQ with reason + `row_fingerprint` (never echoing raw PII).

## Quality Gate Dimensions (Loud Failure)

1. `event_schema`: Draft 2020-12 envelope + `FUSION_RESULT` / `DOCTOR_VALIDATED` conformance (`schema_version="1.0"`).
2. `no_pii` / `no_secrets` / `no_real_patient_data`: `find_pii` + `scripts/check_no_pii.py` clean.
3. `uniqueness` & `not_null` & `accepted_values` & `referential_integrity`: enforced before `marts` / `retraining`.
4. `reconciliation`: `input_count == kept_count + duplicate_count + rejected_count`; mismatch fails loudly.
5. `freshness` & `distribution` & `no_silent_stale`: stale or failed quality checks halt publication rather than serving stale data as current.
