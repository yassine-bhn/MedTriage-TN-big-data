# Big Data ↔ Development Collaboration Handoff (`proposal`)

> **Precedence:** `[[01-decisions]]` wins. Big Data never edits `departments/development/**` or Django app code; Development never edits `departments/big-data/**` or picks ML models. **Nothing `verified`; contacts `unknown` (`needs-human`).**

## Ownership Boundary

- **Development (`[[Development]]`):** Django 5.x + DRF + JWT + Celery + Redis + PostgreSQL (`ADR-0001`), backend **CQRS** (`ADR-0008`: commands mutate state via handlers/invariants; queries return read-only DTOs/projections), frozen OpenAPI + mock (`S0-06`), app audit plumbing, and **transactional outbox → Kafka** publisher.
- **Big Data (`[[Big Data]]`):** data platform (`metriage_data`), frozen event consumers (`schemas/events/*.schema.json`), `raw -> staging -> marts` warehouse, cleaning/quality gates, `SYN-01`/`SYN-02`, frozen splits + leakage log, reproducible retraining dataset, and `ADR-0005` promotion gate mechanics.

## Event Handoff Contract (`M0` / `S4 → S6`)

1. **Outbox-only emission:** Django application code writes `FUSION_RESULT` and `DOCTOR_VALIDATED` events to the PostgreSQL transactional outbox; an outbox relay publishes to Kafka (never app → Kafka direct).
2. **Required envelope invariants:** `schema_version="1.0"`, unique `event_id` (idempotent dedup), RFC3339 UTC `emitted_at`, pseudonymous `subject_id`/`case_id`/`doctor_id`, `source`, `model_versions`, `pipeline_version`, optional `correlation_id`.
3. **Safety & privacy invariants:** `assert_no_pii` clean; no raw audio, no patient images, no secrets; `DOCTOR_REVIEW → VALIDATED` required before entering retraining pool; `EMERGENCY → SAMU 190` (clinician-confirmed); invalid/PII events routed to `rejected` / DLQ (`no silent drop`).
4. **Open `TBD` items needed from Development (`needs-human`):** exact `source` component names, pseudonymization scheme, `final_label`/`corrections`/`original_prediction` payload schemas, `model_versions` slot keys (after G0), `pipeline_version` source, `signature` token semantics, outbox + DLQ operational details, and named contacts.
