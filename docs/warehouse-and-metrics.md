# Warehouse Model (`raw -> staging -> marts`) & Metric Dictionary (`proposal`)

> **Schema spec:** `schemas/warehouse/warehouse-model.yaml`. **Not verified; synthetic-only (`SYN-01`/`SYN-02`); no real patient data; no PII.**

## Layer Contract

1. **`raw` (`raw_<source>__<entity>`):** immutable, append-only landing; privacy minimization/pseudonymization at ingest only; **no business logic**.
2. **`staging` (`stg_<source>__<entity>`):** cleaned, typed (`timestamptz` UTC), `snake_case`, deduplicated on `event_id`; **no business logic**.
3. **`marts` (`dim_*`, `fct_*__<grain>`, `mart_*__<grain>`, `metric_*`):** business-facing conformed dimensions and facts; **every table states an explicit grain**; **no mart built directly on `raw`**; no mixed grain; no fan-out; semantic metrics defined once (no dashboard-only logic).

## Conformed Dimensions

- `dim_subject` (one row per pseudonymous `subject_id`; frozen `assigned_split` assigned once)
- `dim_case` (one row per opaque `case_id`)
- `dim_model_version` (one row per `(slot_name, model_version, pipeline_version)`)

## Metric Dictionary (Semantic Layer)

- `metric_daily_fusion_events`: distinct `event_id` by UTC `emitted_at` date.
- `metric_doctor_validation_rate`: share of `FUSION_RESULT` cases reaching `DOCTOR_REVIEW → VALIDATED`.
- `metric_doctor_correction_rate`: share of `DOCTOR_VALIDATED` events where `was_corrected = true`.
- `metric_under_triage_rate_synthetic` & `metric_red_flag_recall_synthetic`: synthetic-only headline safety metrics with 95% Wilson CI (`ADR-0005`); **not clinical truth**.
