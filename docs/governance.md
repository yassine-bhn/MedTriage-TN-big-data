---
tags: [big-data, governance, DATASETS, MODELS, safety, compliance]
---

# Big Data governance (`[[01-decisions]]` wins; QA steward format; nothing verified)

**Boundary.** Big Data: data platform + governance + retraining on real doctor-validated cases + **gate mechanics**. `SYN-01/02` are fixtures. `[[Clinical AI - ML]]` model choice/training/metrics. `[[Clinical Safety Compliance]]` safety, wording, and the doctor's signature. `[[Development]]` contract + app + audit. `[[QA DevOps Docs]]` **steward keeps `DATASETS.md`/`MODELS.md` format** + CI + DoD. `[[Product]]`. 

## Registers (canonical, not duplicated)

`[[datasets]]` `vision/datasets.md` + `[[models]]` `vision/models.md`; `[[01-decisions]] §7/§8`, `ADR-0005`, `ADR-0006`. `vision/` **unchanged**. We **propose entries**; steward fills. **Nothing verified.** 

- **DATASETS minimum** `[[datasets]]` §7. Status `candidate→approved→in-use→retired`, `rejected`. Real clinical rows are valid. Record the licence stated by the source (S0-11). Attribution → `DATASETS §9` + cards + About + Word. `.env` and API tokens stay out of git. 
- **Splits** patient/source/cluster; never random image-level on near-dups; **leakage + de-dup log before any metric** `[[datasets]] §6`. 
- **SYN-01/02** are fixtures; generator+seed+schema recorded. They do not replace real cases. Dataset cards live in `docs/dataset-cards/`.
- **MODELS** `[[models]]` §4 minimum; registered before adapter; no hard-coded model; slot names frozen in `[[01-decisions]]` §5; metrics+95% CI + calibration + under-triage + red-flag recall; card wording for the doctor to review; reproducible; `candidate→registered→champion`, rejected kept; **promotion log `[[models]]` §5**; **Sprint 6 only `ADR-0005`; no regression; owner is the treating doctor with Clinical AI; G3.** We produce `model_versions` + `models/registry/promotions.jsonl` + model-card stubs.

## Rejected / out-of-scope (Big Data additions)

Brain MRI and bone stretch are not v1. Do not invent a licence name. `.env` and API tokens stay out of git. `burned_in_id_check` stays a model slot. 

## `01-decisions`

`[[01-decisions]]` wins. Real doctor, real patients, real medicines, real pictures, and real X-rays are in scope (§1, §4, §5, §7). 
