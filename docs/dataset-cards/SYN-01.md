---
tags: [big-data, dataset-card, SYN-01, synthetic]
---

# Dataset card — SYN-01 (synthetic triage conversations/cases)

- **Name/version/hash:** SYN-01 v1; generated; `dataset_version` = sha256 canonical rows (per run).
- **Source URL:** self-generated (`metriage_data.synthetic.syn01`, seed); no external source; **no real patient data**.
- **Licence + attribution:** Apache-2.0 (this repo); synthetic; **no real patient data**; nothing invented from real patients. `needs-human` confirm repo licence.
- **How collected/labelled:** synthetic generator + fixed synthetic phrase table; labels synthetic suggestions, **not clinical truth**; no clinician; `candidate`.
- **Size per class/split:** per run; not clinically representative; **not for real training**.
- **Patient/source structure:** pseudonymous synthetic `subject_id`/`case_id`; no real patients.
- **Known biases/gaps:** tiny synthetic; no real Derja/French clinical coverage; **not clinical**; language mix synthetic.
- **Intended use:** pipeline testing + `[[Clinical AI - ML]]` evaluation scaffolding; **out-of-scope:** clinical training/deployment, real patient data.
- **Personal-data/consent:** none; no PII; no real patient data; no volunteer data.
- **De-dup + leakage:** n/a for synthetic; protocol documented for downstream.
- **Processing command:** `python scripts/gen_syn01.py --n N --seed S --out ...`.
- **Contact:** `[[Big Data]]`; `needs-human`.
- **Status:** `candidate`; **nothing verified**; synthetic-only.
