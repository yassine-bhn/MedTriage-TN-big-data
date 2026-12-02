---
tags: [big-data, dataset-card, SYN-02, synthetic]
---

# Dataset card — SYN-02 (synthetic event stream)

- **Name/version/hash:** SYN-02 v1; `schema_version=1.0`; seeded; `events_schema_version=1.0`; per-run.
- **Source URL:** self-generated (`metriage_data.synthetic.syn02`, seed); **frozen contract v1** `schemas/events/`; no external source; **no real patient data**. `TBD→filled` here; original note `SYN-02 TBD`.
- **Licence + attribution:** Apache-2.0; synthetic; no real patient data; `needs-human`.
- **How collected/labelled:** synthetic `FUSION_RESULT` + `DOCTOR_VALIDATED`; synthetic doctor; **not clinical truth**; `label_source=synthetic-doctor`; corrections synthetic. `candidate`.
- **Size:** `n_cases`, `validated_fraction`, `correction_fraction` per run; pseudonymous synthetic ids; no real patients.
- **Intended use:** exercise streaming→warehouse→retraining→gate; **no real patient data**; not clinical.
- **Personal-data/consent:** none; no PII; no real patient data; no volunteer.
- **Schema validation:** `jsonschema` against `schemas/events/*.schema.json`; `assert_no_pii`.
- **Processing command:** `python scripts/gen_syn02.py --n N --seed S --out ...` or `pipelines/streaming/syn02_producer.py`.
- **Contact:** `[[Big Data]]`; `needs-human`. **Status:** `candidate`; synthetic-only; nothing verified.
