# Dataset card — EXT-FEDMML-ED-TRIAGE

**Status:** `candidate` + `blocked` for data-file download because Hugging Face reports `gated:"auto"` and data-file request returned HTTP 401; CC-BY-4.0 licence readable on source card but **not** sufficient; **not** `approved` for clinical training; **not** `in-use`; `needs-human` for access/licence/clinician sign-off; `blocked` for any real-patient-data interpretation.
**Proposal; nothing verified.** `01-decisions.md` wins. `vision/` unedited. **Not a medical device; never a diagnosis.** **No real patient data. No PII.** **not legal advice.** Synthetic-only.

## Source / provenance

- **ID:** `EXT-FEDMML-ED-TRIAGE` (external; not a MedTriage-TN source; not `SYN-01`; not `SYN-02`; not `KB-01`; not a `VALIDATED` retraining row).
- **Name:** FedMML Emergency Department Triage Dataset.
- **Host:** Hugging Face datasets.
- **URL:** `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage`
- **Data file:** `fedmml_ed_triage_dataset.csv` via `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/fedmml_ed_triage_dataset.csv`
- **Dataset card read before fetch:** `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/README.md` (`license: cc-by-4.0`, synthetic, no real patient data, 87,234 rows, English only; self-reported; `unknown` until local profile confirms structure). 
- **Contact from source card:** source contact field exists; **not copied**; no PII added; `needs-human` for contacting source owner.
- **Collection:** entirely synthetic emergency-department encounters; generated to match real ED patterns; not real patient data; no human annotators; ESI assigned by simulated logic. Source states 6 hospitals / 3 countries (Denmark, Turkey, Latvia); not Tunisian Arabic/French/Derja; not clinician-verified for MedTriage-TN.
- **Label provenance:** `esi_level` ESI-1..ESI-5 from synthetic generation; **not** MedTriage-TN clinician `VALIDATED`; `final_label` schema `unknown`/`TBD`; no silent mapping to MedTriage-TN urgency; `reviewed_by: pending`.
- **Personal-data / consent status:** source claims no real patient data; **still run local no-PII scan**; drop `encounter_id`, `patient_id`, `site_id`, `country`, `arrival_timestamp`, and other extras from cleaned output; synthetic IDs not retained; no raw audio; no patient images; no secrets.
- **Licence:** **Creative Commons Attribution 4.0 International (CC BY 4.0)** per source dataset card. Re-check before any redistribution; commercial use allowed per CC BY 4.0 text on source card; **not legal advice**. **Attribution required.** No incompatible licence identified from source card; `needs-human` for legal/INPDP review before any clinical use. 
- **Required attribution text (copy; verify before publication):** `FedMML Emergency Department Triage Dataset, CC BY 4.0, https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage ; Laitinen-Fredriksson Lundström-Imanov, G.O.Y. & Dulger, S.B. (2024). Federated Multimodal Learning for Real-Time Emergency Department Triage Optimization... Preprint submitted to Elsevier.` Source card also includes BibTeX; `docs/dataset-cards` reused for app About + Word only after human review; **no fabricated attribution.**
- **Known biases / gaps (source-stated + local checks):** synthetic; not real clinical data; not validated for patient care; European ED settings only; English-only; no Tunisian Derja/French/code-switch; no Tunisian/INPDP context; rare presentations missing; COVID-period effects; ESI inter-observer variability not modeled; vitals/labs missingness simulated; template-based notes; source confounding possible; not matched to MedTriage-TN red-flag rules or `KB-01`; no red-flag deterministic YAML validation; `unknown` where not profiled. 
- **Intended use here:** reproducible **non-clinical** data-scientist bootstrap: profile raw; build cleaned engineering CSV/Parquet subset; frozen patient-level split rehearsal; no-PII check; schema for later backend event ingestion. **Not** clinical training; **not** promotion; **not** red-flag rule source; **not** `KB-01`; **not** `SYN-01`; **not** `SYN-02`; **not** `VALIDATED`.
- **Out-of-scope use:** diagnosis; prescriptions/dosages; clinical deployment; real patient data; `EMERGENCY`→SAMU 190 logic; model promotion; red-flag override; anything requiring `reviewed_by` signed; Tunisian language adaptation without separate licensed corpora; commercial redistribution without re-reading CC BY 4.0 + `needs-human` legal.
- **Contact:** source contacts above; `needs-human` clinician + legal/INPDP + licence reviewer + Big Data owner + Clinical AI/ML owner + QA steward; named owners `unknown`. 

## Look before fetch

- Dataset card read before downloading data files. **No row in `vision/datasets.md` edited**; canonical `DATASETS.md` remains `vision/datasets.md`; QA steward keeps format. `S0-11`. `TBD`→replace; `DEFAULT` vetoable; `blocked` if licence unclear; `needs-human`.
- No real patient data; no PII; no secrets; no raw audio; no patient images; no PII in events/logs; no real data on foreign platforms (we only read a public dataset; **nothing real is uploaded**; no Kaggle/Colab/HF upload). 
- **Fetch date:** 2026-11-30 (agent). **Gated:** **yes** (`gated:"auto"`); data-file request returned HTTP 401; access request/log `needs-human`; no token used; no secrets. **Verified:** source card verified locally via `webfetch`; data file **not** downloaded; local profile **not** run; **not** clinical/legal verified; **not** `approved` for clinical use.

## Local artifacts (reproducible; no PII; **planned, not created** while `blocked`)

- Raw (source-downloaded; not committed as verified; no real patient data claimed): `departments/big-data/data/raw/ext-fedmml-ed-triage/fedmml_ed_triage_dataset.csv`.
- Cleaned minimal engineering subset (extra parameters deleted): `departments/big-data/data/processed/ext-fedmml-ed-triage/cleaned.csv` + `cleaned.parquet` if supported. 
- Frozen split assignments (split key = synthetic patient-level key used for split only; **not** retained in cleaned output; deterministic hash; never random per-row; no random image-level relevance here): `departments/big-data/data/processed/ext-fedmml-ed-triage/split_assignments.csv` with `split_key_hash`, `split` (`train`/`validation`/`test`). `split_key` raw synthetic id not emitted. **Frozen seed:** `7`. **Split protocol:** patient-level `split_key` (source synthetic `patient_id`) → SHA-256 → bucket 0..9999; train < 7000; validation 7000..8499; test >= 8500. Not source-confounded check complete; `needs-human`. 
- Leakage / de-dup log: `departments/big-data/docs/leakage-log.md` + `departments/big-data/data/processed/ext-fedmml-ed-triage/leakage-report.json`. Required before any metric; **no model metric reported**; exact duplicate check run; near-duplicate `unknown`/not complete; source-confound `unknown`; test not used for selection. 
- Profile reports: `departments/big-data/data/processed/ext-fedmml-ed-triage/profile-raw.*`, `profile-cleaned.*`. 
- Processing script: `departments/big-data/scripts/prepare_ext_fedmml_ed_triage.py`. 
- Manifest: `departments/big-data/data/processed/ext-fedmml-ed-triage/manifest.json` (data_version, split_protocol, seed, config, command, environment, model_versions=`unknown`, pipeline_version, synthetic=true, no_real_patient_data=true; `schemas/retraining/retraining-manifest.schema.json` fields; **not** a registered model run; **not** re-runnable→not registered until verified).

## Cleaned subset — which parameters kept / deleted

**Keep (minimal for non-clinical triage-NLU bootstrap; not hard-coded clinical features; `needs-human` to finalize `final_label` schema):**
- `chief_complaint` (source text; no PII scan; not guaranteed real patient language; synthetic).
- `clinical_notes` (source text; synthetic; not MedTriage-TN patient transcript; not clinician `VALIDATED`; no PII scan). **Not** used to invent diagnosis.
- `esi_level` (original target; ESI 1-5; **not** mapped silently to MedTriage-TN `EMERGENCY`/`DOCTOR_REVIEW`/`VALIDATED` or `final_label`; `needs-human`).
- `language` = `en`; `synthetic` = true; `no_real_patient_data` = true; `license` = `CC-BY-4.0`; `source_id` = `EXT-FEDMML-ED-TRIAGE`; `split` from frozen assignments. These are metadata, not model features.

**Delete / drop (user-requested extra parameter removal + no-PII):**
- `encounter_id`, `patient_id`, `site_id`, `country`, `arrival_timestamp`, `age`, `sex`, 
- `systolic_bp`, `diastolic_bp`, `heart_rate`, `respiratory_rate`, `temperature`, `spo2`, `pain_score`, 
- `wbc`, `hemoglobin`, `platelet_count`, `sodium`, `potassium`, `creatinine`, `glucose`, `troponin`, `bnp`, `lactate`, `inr`.
Rationale: not needed for minimal MedTriage-TN triage-NLU bootstrap; avoid scope creep; avoid sensitive health data fields; `01-decisions §6` triage NLU does not require labs/vitals v1; user asked to remove extra parameters. **Deletion does not make clinical use safe.**

## Frozen split / no-leakage (proposal; not verified)

- Split by **patient-level `split_key`** (synthetic source `patient_id` used only for splitting; dropped from output); **never random per-row**; `unknown` source/cluster structure beyond source-stated synthetic generation; source-confound `needs-human`. 
- `split_key_hash = sha256(patient_id).hexdigest()`; raw split key not written. 
- Bucket = int(first 8 hex chars, base16) mod 10000. `train` < 7000; `validation` 7000-8499; `test` >= 8500. Seed `7` recorded; **test not used for model choice**; no model metric reported. 
- Exact duplicate check: `(chief_complaint, clinical_notes, esi_level)` normalized; duplicates removed deterministically keeping first sorted by original order; duplicate counts recorded. **Near-duplicate check not complete**; `needs-human`. 
- Preprocessing would be fit inside train only for any future model; not applicable now. 

## Later backend lifecycle (explicit; not started)

This cleaned bootstrap is **not** the future MedTriage-TN retraining source. Later, data comes from **Development/backend frozen event contract v1** (`schemas/events/*.schema.json`, `schema_version=1.0`, `event_type` `FUSION_RESULT` / `DOCTOR_VALIDATED`, `assert_no_pii`, pseudonymous, no PII, no raw audio/patient images, no silent drop + DLQ), not Kaggle/HF. Big Data consumes `VALIDATED` + doctor `corrections` + `original_prediction` + `final_label` + `model_versions` + `pipeline_version` through outbox→Kafka; CQRS commands mutate, queries read; Spark builds retraining dataset; frozen splits + leakage log; **gated promotion only Sprint 6 ADR-0005**; no regression under-triage + red-flag recall; `EMERGENCY→SAMU 190`; `DOCTOR_REVIEW→VALIDATED`; first promotion owner `needs-human`; G3 >=1 promoted + >=1 rejected; nothing hard-coded; adapter + registry; `TBD`. 
**Unknown (not invented):** backend source names; pseudonymization scheme; `final_label` schema; `corrections` schema; `original_prediction` schema; `model_versions` keys; `model_version` source; `pipeline_version` source; signature semantics; outbox + DLQ details; OpenAPI + mock; contacts. 

## Human gates

`needs-human`: clinician; legal/INPDP; licence reviewer; Big Data + Development contacts; named dataset owner; named model owner; QA steward; G0/G2/G3; `reviewed_by`; KB-01; NEG-05; SAMU 190 clinician-confirmed 190 (197/198); `ADR-0002` imaging target `blocked`; `S0-11`; first promotion owner; `final_label` schema; no silent verified. 
