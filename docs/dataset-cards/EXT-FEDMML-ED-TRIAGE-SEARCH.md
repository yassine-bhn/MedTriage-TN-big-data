# FedMML Emergency Department Triage Dataset — complete search description

**Search key:** `EXT-FEDMML-ED-TRIAGE`  
**Source name:** FedMML Emergency Department Triage Dataset  
**Host:** Hugging Face datasets  
**Dataset page:** `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage`  
**Exact raw data link:** `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/fedmml_ed_triage_dataset.csv`  
**Source card:** `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/README.md`  
**API metadata:** `https://huggingface.co/api/datasets/olaflaitinen/fedmml-ed-triage`  
**Homepage:** `https://github.com/olaflaitinen/fedmml-triage`  
**Repository:** `https://github.com/olaflaitinen/fedmml-triage`  
**Paper title:** `Federated Multimodal Learning for Real-Time Emergency Department Triage Optimization: A Privacy-Preserving Framework Integrating Clinical Notes, Vital Signs, and Laboratory Data`  
**Paper status:** preprint submitted to Elsevier; source-card citation; not independently verified  
**Source DOI from API metadata:** `10.57967/hf/7825`; not independently verified  
**Proposal status:** `candidate`; **not** `verified`; **not** `approved`; **not** `in-use`; not clinical; no real patient data; no PII; no secrets; `needs-human`; `TBD→replace`; `DEFAULT` vetoable; `01-decisions.md` wins; `vision/` unchanged; not a medical device; never a diagnosis; not legal advice.

---

## 1. One-paragraph search description

A synthetic English-language emergency-department triage dataset of **87,234 encounters** per source card, generated to match real ED patterns while containing no real patient data. Each row has one encounter/patient case with synthetic IDs, demographics, arrival time, chief complaint, clinical note, vital signs, laboratory values, missingness, and an **Emergency Severity Index (ESI) level 1–5** target. It is designed for reproducible triage-classification research, multimodal/federated-learning research, and non-diagnostic clinical-AI prototyping. For MedTriage-TN, it can only be a **non-clinical engineering bootstrap** candidate: not Tunisian Arabic/Derja/French/code-switch, not clinician `VALIDATED`, not `KB-01`, not `SYN-01`, not `SYN-02`, not a MedTriage-TN `final_label` schema match, not a red-flag source, not a model-promotion source. Currently **raw data access is `blocked`** because Hugging Face reports `gated:"auto"` and raw CSV request returns **HTTP 401**; no raw data has been downloaded.

---

## 2. Exact source-card metadata

| Field | Value |
|---|---|
| `id` | `olaflaitinen/fedmml-ed-triage` |
| `author` | `olaflaitinen` |
| `_id` | source API `_id` not copied; not needed; not verified |
| `sha` | `95ab75c13db86fbd71559c936c0e44cbdc2d0080` per API read; not independently verified |
| `lastModified` | `2026-02-15T14:24:57.000Z` per API read; not independently verified |
| `createdAt` | `2026-02-15T14:15:07.000Z` per API read; not independently verified |
| `private` | `false` |
| `gated` | `auto` |
| `disabled` | `false` |
| `license` | `cc-by-4.0` |
| `language` | `en` |
| `size_categories` | `10K<n<100K` |
| `task_categories` | `tabular-classification`, `text-classification` |
| `task_ids` | `multi-class-classification`, `medical-triage`, `federated-learning` |
| `pretty_name` | `FedMML Emergency Department Triage Dataset` |
| `downloads` | `77` per API read; not a quality metric; not verified |
| `likes` | `8` per API read; not a quality metric; not verified |
| `usedStorage` | `22622330` per API read; not verified |
| `download_size` | `22000000` bytes per source card; not verified |
| `dataset_size` | `23068672` bytes per source card; not verified |
| `region` | `us` per API tag; not clinical/legal verification |
| `synthetic-data` | source tag; source says entirely synthetic; local no-PII scan not run on downloaded raw |
| `siblings` | `.gitattributes`, `README.md`, `fedmml_ed_triage_dataset.csv` |
| `config_name` | `default` |
| `data_files` | split `train`, path `fedmml_ed_triage_dataset.csv` |
| `split name` | `full` |
| `num_examples` | `87234` per source card; not independently verified |
| `num_bytes` | `23068672` per source card; not independently verified |
| `fetch date` | `2026-11-30` agent read; source card read; raw not downloaded |
| `raw download status` | HTTP `401`; `blocked`; no token used; no secrets; no real data uploaded |

### Source tags recorded

`task_categories:tabular-classification`, `task_categories:text-classification`, `task_ids:multi-class-classification`, `language:en`, `license:cc-by-4.0`, `size_categories:10K<n<100K`, `doi:10.57967/hf/7825`, `region:us`, `medical`, `healthcare`, `emergency-medicine`, `federated-learning`, `multimodal`, `privacy-preserving`, `clinical-decision-support`, `triage`, `synthetic-data`.

---

## 3. Dataset description

### Summary

The FedMML Emergency Department Triage Dataset contains **synthetic emergency department encounters**. Source says **87,234** synthetic encounters from **6 hospitals across 3 countries** (**Denmark, Turkey, Latvia**), integrating **clinical notes**, **vital signs**, and **laboratory data** for predicting **Emergency Severity Index (ESI) levels 1–5**.

### Supported tasks / intended uses per source card

- Multi-class classification of ESI 1–5.
- `tabular-classification`.
- `text-classification`.
- medical triage research.
- Federated Learning: multi-institutional collaboration without data sharing.
- Multimodal Fusion: combining clinical notes, vital signs, laboratory data.
- Privacy-Preserving ML: research on differential privacy and secure aggregation.
- Clinical AI research; **models require validation before clinical deployment**.
- Reproducible research.
- Non-diagnostic clinical AI prototyping.
- Study non-IID distributions across hospitals/sites.
- Federated-learning experiments; centralized baselines; traditional ML baselines; privacy-preserving methods.
- **Not** direct patient-care use without proper validation.
- **Not** a real-patient-data source; **not** a real clinical-validation dataset.

### Out of scope / MedTriage-TN safety limits

- No real patient data.
- No clinical deployment.
- No diagnosis; no `you have X`.
- No prescriptions or dosages v1.
- No medical device.
- Doctor always in loop; `DOCTOR_REVIEW→VALIDATED`.
- No silent clinical `VALIDATED`.
- No `KB-01` derivation.
- No red-flag rule derivation; **rules before models**; deterministic clinician-reviewed YAML no-ML red-flag override.
- No `SAMU 190` logic from this dataset; `EMERGENCY→SAMU 190`; SAMU 190 configurable + clinician-confirmed; 197/198 `needs-human`.
- No model promotion; no hard-coded model; adapter + registry active version; `imaging` fixed only where applicable; `ADR-0002` `blocked`.
- No invented metrics; no clinical claims; no legal advice; no invented licence/provenance; `not verified`.
- No real data on foreign platforms; no upload to Kaggle/Colab/HF; no secrets/PII in git/logs/notes.

---

## 4. Data structure

**Grain:** one row = one synthetic emergency-department encounter.  
**Source IDs:** `encounter_id`, `patient_id`, `site_id` are source fields; **drop** for cleaned MedTriage-TN output; synthetic does not mean retain PII-like IDs.  
**Original file:** `fedmml_ed_triage_dataset.csv`.  
**Original split:** single full file; source suggests site-based, temporal, or random stratified splits; **MedTriage-TN will not use random per-row split**; frozen patient/source/cluster split required.  

### All original fields

| Field | Type | Description | Keep/drop for minimal MedTriage-TN cleaned subset |
|---|---|---|---|
| `encounter_id` | string | Synthetic encounter identifier e.g. `ENC3005432`. | **Drop**; no PII-like ID retained. |
| `patient_id` | string | Synthetic patient identifier e.g. `PAT045123`. | **Drop output**; may use **only internally** for patient-level split; hash `split_key`; no raw key emitted. |
| `site_id` | int64 | Synthetic hospital/site number `1..6` per source. | **Drop**; source-confound check required; no `site_id` output. |
| `country` | string | Synthetic country e.g. `Denmark`, `Turkey`, `Latvia`. | **Drop**; not Tunisian; no country output. |
| `age` | int64 | Synthetic patient age; source says matched to published ED statistics. | **Drop** for minimal v1; not required by `01-decisions` triage NLU; no clinical inference. |
| `sex` | string | Synthetic sex `M`/`F`; source says balanced ~51% female. | **Drop**; no clinical inference. |
| `arrival_timestamp` | timestamp[s] | Synthetic arrival time e.g. `2022-08-15 14:23:00`; 2020–2023 source period incl. COVID. | **Drop**; no temporal leakage; no output. |
| `chief_complaint` | string | Free-text triage complaint e.g. `Chest pain`; source says English medical text. | **Keep** for non-clinical text bootstrap; scan no-PII; not Tunisian; not clinician verified. |
| `clinical_notes` | string | Synthetic triage nurse assessment; template-based; source says ~98.2% complete; realistic medical terminology. | **Keep** for non-clinical text bootstrap; scan no-PII; not patient transcript; not `VALIDATED`. |
| `systolic_bp` | float64 | Synthetic systolic blood pressure; source says ~93.7% vitals complete. | **Drop** minimal v1. |
| `diastolic_bp` | float64 | Synthetic diastolic blood pressure. | **Drop** minimal v1. |
| `heart_rate` | float64 | Synthetic heart rate. | **Drop** minimal v1. |
| `respiratory_rate` | float64 | Synthetic respiratory rate; more missing in lower acuity per source. | **Drop** minimal v1. |
| `temperature` | float64 | Synthetic body temperature. | **Drop** minimal v1. |
| `spo2` | float64 | Synthetic oxygen saturation. | **Drop** minimal v1. |
| `pain_score` | float64 | Synthetic pain score; missingness possible. | **Drop** minimal v1. |
| `wbc` | float64 | Synthetic white blood cell count; ~69.5% labs complete source. | **Drop** minimal v1. |
| `hemoglobin` | float64 | Synthetic hemoglobin. | **Drop** minimal v1. |
| `platelet_count` | float64 | Synthetic platelet count. | **Drop** minimal v1. |
| `sodium` | float64 | Synthetic sodium. | **Drop** minimal v1. |
| `potassium` | float64 | Synthetic potassium. | **Drop** minimal v1. |
| `creatinine` | float64 | Synthetic creatinine. | **Drop** minimal v1. |
| `glucose` | float64 | Synthetic glucose. | **Drop** minimal v1. |
| `troponin` | float64 | Synthetic troponin. | **Drop** minimal v1. |
| `bnp` | float64 | Synthetic BNP. | **Drop** minimal v1. |
| `lactate` | float64 | Synthetic lactate. | **Drop** minimal v1. |
| `inr` | float64 | Synthetic INR. | **Drop** minimal v1. |
| `esi_level` | class_label int | Target ESI 1–5. | **Keep original**; no silent mapping to MedTriage-TN `EMERGENCY`/`DOCTOR_REVIEW`/`VALIDATED`; `final_label` schema `unknown`/`TBD`. |

### ESI target labels

| Value | Meaning per source card |
|---|---|
| `1` | ESI-1 Immediate |
| `2` | ESI-2 Emergent |
| `3` | ESI-3 Urgent |
| `4` | ESI-4 Less Urgent |
| `5` | ESI-5 Non-Urgent |

### Source example row (from source card; not invented)

```json
{
  "encounter_id": "ENC3005432",
  "patient_id": "PAT045123",
  "site_id": 3,
  "country": "Turkey",
  "age": 67,
  "sex": "M",
  "arrival_timestamp": "2022-08-15 14:23:00",
  "chief_complaint": "Chest pain",
  "clinical_notes": "67yo M c/o Chest pain. Patient in moderate distress...",
  "systolic_bp": 165.0,
  "diastolic_bp": 95.0,
  "heart_rate": 102.0,
  "respiratory_rate": 22.0,
  "temperature": 37.8,
  "spo2": 94.0,
  "pain_score": 7.0,
  "wbc": 11.2,
  "hemoglobin": 13.8,
  "platelet_count": 235.0,
  "sodium": 138.5,
  "potassium": 4.1,
  "creatinine": 1.2,
  "glucose": 145.0,
  "troponin": 0.12,
  "bnp": 280.0,
  "lactate": 1.8,
  "inr": 1.1,
  "esi_level": 2
}
```

---

## 5. Source-card data collection and label provenance

### Synthetic data

Source says dataset is **entirely synthetic**, generated to statistically match real emergency department patterns while protecting patient privacy. **No real patient data.** Source says no human annotators.

### Demographic sampling

- Age/sex distributions matched to published ED statistics.
- ~51% female source claim.
- Adult ED population representative source claim.
- Geographic diversity: Denmark, Turkey, Latvia; 6 sites; 12,415–18,234 encounters per site source claim; not verified locally.
- Source says European healthcare settings only; may not represent other continents; not Tunisian.

### ESI distribution / annotation

- ESI levels assigned by simulated logic; no human annotators.
- `esi_level` assigned based on simulated clinical severity, vital sign stability, chief complaint acuity, resource utilization needs.
- Source says matches real-world ESI triage system.
- Source says ESI-3 most common ~47% source claim; not verified locally.
- **ESI interobserver variability not modeled.**
- **Not clinician-verified for MedTriage-TN.**
- **Not compatible automatically with `reviewed_by` signed; `reviewed_by: pending`.**

### Vital signs generation

- Generated from ESI-conditional distributions.
- Critical vitals for ESI-1; normal-ish for ESI-4/5 source claim.
- Missingness simulated based on ED workflows; vitals ~93.7% complete source claim.
- Laboratory values sampled from clinical reference ranges with ESI-dependent abnormalities; missingness simulated because labs ordered selectively; ~69.5% labs complete source claim.

### Clinical notes generation

- Template-based notes with realistic medical terminology.
- Source says clinical terminology/notes in medical English following emergency medicine documentation practices.
- Source says `clinical_notes` ~98.2% complete.
- **English-only; not Tunisian Arabic/Derja/French/code-switch.**

### Missingness

- Simulated; not random necessarily.
- `clinical_notes` ~98.2% complete source claim.
- Vitals ~93.7% complete source claim.
- Labs ~69.5% complete source claim.
- Source says `systolic_bp`, `diastolic_bp`, `respiratory_rate` more frequently missing in lower acuity; `pain_score` missing possible; exact mechanism `unknown`.
- Local missingness not computed because raw not downloaded.

---

## 6. Source-card splits

Original dataset is one full file. Source suggests possible splits:

1. **Site-based** federated split: 6 sites; 12,415–18,234 encounters each source claim.
2. **Temporal** validation: 4 years 2020–2023 ~25% each source claim.
3. **Random stratified**: 70/15/15 train/val/test source suggestion.

### MedTriage-TN override

**Do not use random per-row split.** Use frozen **patient-level** split key (`patient_id` synthetic source; hash; raw key not output); fallback **source-level** or **cluster-level** if patient key absent; no random image-level relevance here but no random per-row for triage. `split_key` assigned exactly one `train`/`validation`/`test`. `seed=7` proposed. Source-confound check required. No model selection on test. 

Proposed frozen split protocol after raw download:

```text
split_key_hash = sha256(patient_id).hexdigest()
bucket = int(split_key_hash[0:8], 16) mod 10000
train = bucket < 7000
validation = 7000 <= bucket < 8500
test = bucket >= 8500
```

This is **planned, not emitted**, because raw data is not downloaded. No clinical split approval. 

---

## 7. Minimal cleaned output proposal

**Output targets (not created yet):**

```text
departments/big-data/data/processed/ext-fedmml-ed-triage/cleaned.csv
departments/big-data/data/processed/ext-fedmml-ed-triage/cleaned.parquet
departments/big-data/data/processed/ext-fedmml-ed-triage/split_assignments.csv
departments/big-data/data/processed/ext-fedmml-ed-triage/leakage-report.json
departments/big-data/data/processed/ext-fedmml-ed-triage/profile-raw.md
departments/big-data/data/processed/ext-fedmml-ed-triage/profile-raw.json
departments/big-data/data/processed/ext-fedmml-ed-triage/profile-cleaned.md
departments/big-data/data/processed/ext-fedmml-ed-triage/profile-cleaned.json
departments/big-data/data/processed/ext-fedmml-ed-triage/manifest.json
```

### Keep fields

- `chief_complaint`
- `clinical_notes`
- original `esi_level`
- `language` = `en`
- `synthetic` = `true`
- `no_real_patient_data` = `true`
- `license` = `CC-BY-4.0`
- `source_id` = `EXT-FEDMML-ED-TRIAGE`
- `split` = `train` / `validation` / `test`

### Drop fields

- `encounter_id`
- `patient_id` output; use only for split hashing; no raw key emitted
- `site_id`
- `country`
- `age`
- `sex`
- `arrival_timestamp`
- `systolic_bp`, `diastolic_bp`, `heart_rate`, `respiratory_rate`, `temperature`, `spo2`, `pain_score`
- `wbc`, `hemoglobin`, `platelet_count`, `sodium`, `potassium`, `creatinine`, `glucose`, `troponin`, `bnp`, `lactate`, `inr`

### Split assignments output

- `split_key_hash`
- `split`
- raw `patient_id` not output
- `source_id`
- no PII

### Metadata

- `data_version` `TBD`
- `split_protocol` frozen patient/source/cluster; no random per-row
- `seed` `7` proposed
- `config`
- `command`
- `environment`
- `model_versions` `unknown`; no model
- `pipeline_version` `TBD`
- `synthetic=true`
- `no_real_patient_data=true`
- `not_clinical_verified=true`
- `reviewed_by=pending`
- `not verified`

---

## 8. Data-quality / no-PII / leakage gates

### Data quality

Before any analysis:

- run `scripts/profile_data.py` on raw.
- row count reconciles with source `87234`; `unknown` until executed.
- grain one row = one synthetic encounter.
- no real patient data; no PII; no secrets; no raw audio; no patient images.
- no fabricated source; no invented licence; no invented metrics.
- inspect missingness per key column; placeholder hunt `0`, `-1`, `999`, `1900-01-01`, `N/A`, `unknown`, empty string.
- range checks; units; timezones; categorical consistency.
- target `esi_level` values `1,2,3,4,5`; no target reconstruction invented; `final_label` `unknown`/`TBD`.
- no outcome-not-yet-known rows; no retroactive labels; `unknown`.
- fit preprocessing inside training only for any future model; not applicable now.
- source `clinical_notes` not treated as clinician `VALIDATED`.

### No-PII / secrets

- `check_no_pii` required on raw + cleaned + docs.
- drop IDs; no `patient_id`, `encounter_id`, `mrn`, `email`, `phone`, `name`, `address`, `dob`, secrets, tokens.
- no token in chat/git/notes/logs.
- no real data on foreign platforms.
- no raw audio/patient images.
- no PII in events/logs.

### Leakage / de-dup

Required before any metric:

1. exact duplicates by content hash; within/across sources.
2. near-duplicates by key-subset / text similarity; within/across train/validation/test; `unknown` until run.
3. no entity overlap across splits; patient/source/cluster split.
4. no random per-row split; no random image-level split on near-dups.
5. time respected; no future leakage; `arrival_timestamp` dropped.
6. no post-outcome fields; no retroactive status; no `VALIDATED` output injected.
7. target-derived transforms fit inside training only.
8. no preprocessing fit outside folds.
9. source-confound test: source/site/country vs target; `unknown` until run.
10. test not used for feature selection/model choice; test touched once final.
11. no metric before leakage checklist; no clinical metric; no promotion.
12. `leakage-log` append-only; `unknown` not invented.

### Data scientist status

- `profile_data.py` **not run**; raw not downloaded.
- no cleaned output; no no-PII raw scan; no leakage report; no split assignments; no baseline; no model; no metric.
- `data-scientist` discipline: look at data first; every number from executed code; baseline before complexity; uncertainty; no causal upgrade; no `verified` claim.
- **Not fit for clinical use**; only non-clinical bootstrap if access + human gates satisfied.

---

## 9. Source-card benchmark claims — not MedTriage-TN results

Source card says **Benchmark Performance** from paper; **self-reported; not verified; not reproduced; not clinical; not `metrics+95%CI`; not under-triage/red-flag recall; not MedTriage-TN safety non-regression**:

- `FedMML`: AUROC `0.923`; Accuracy `89.2%`
- Centralized Multimodal: AUROC `0.931`
- Traditional Triage: AUROC `0.762`

**No new metric is claimed by us.** `01-decisions` requires metrics+95%CI, calibration, under-triage + red-flag recall, safety non-regression for model promotion; not satisfied.

---

## 10. Known biases / limitations / gaps

### Source-card stated

- Synthetic nature; not real clinical data.
- Statistically calibrated synthetic does not equal real-world complexity.
- Requires validation before clinical deployment.
- Not standalone clinical dataset.
- Missing rare conditions; common ED presentations only.
- European healthcare settings only; Denmark, Turkey, Latvia; not Tunisian; may not represent other continents.
- English-only clinical notes/chief complaints.
- COVID-19 pandemic period 2020–2023 may affect generalizability.
- ESI interobserver variability not modeled.
- Template-based notes.
- Simulated missing data.
- No human annotators.
- Possible NON-IID across sites.
- Source `clinical_notes` synthetic but realistic; not `KB-01`.
- No `reviewed_by` signed.
- No MedTriage-TN safety wording validation.
- No `final_label` schema match.
- No `SAMU 190` validation.
- No red-flag deterministic rule validation.
- No Derja/French/Arabic code-switch coverage.
- No real patient data; but no real-data transfer; no PII scan locally yet.

### Unknown until raw + human review

- exact `null` vs empty vs sentinel behavior.
- exact `esi_level` numeric storage.
- duplicate counts.
- near-dup counts.
- source confounding.
- `final_label` schema.
- `corrections` schema.
- `original_prediction` schema.
- `model_versions` keys.
- `model_version` source.
- `pipeline_version` source.
- signature semantics.
- outbox + DLQ details.
- backend source names.
- pseudonymization scheme.
- backend event examples.
- OpenAPI + mock version.
- clinical owner names.
- legal/INPDP approval artifacts.
- licence re-check artifacts.
- `KB-01`.
- red-flag YAML signed `reviewed_by`.
- `SAMU 190` clinician confirmation.
- `reviewed_by` signer.
- G0/G2/G3 evidence.
- first promotion owner.
- G3 promoted/rejected registry.
- `not verified`.

---

## 11. Licence + attribution

### Licence

**Creative Commons Attribution 4.0 International (CC BY 4.0).**  
Source card says free to share/adapt for any purpose with appropriate credit. HF metadata `license:cc-by-4.0`. **not legal advice**; re-check before redistribution/publication; `S0-11`; `needs-human` legal/licence reviewer. User-provided `(user,date)` licence confirmation is not agent verification.

### Required attribution proposal (not final legal advice)

```text
FedMML Emergency Department Triage Dataset, Creative Commons Attribution 4.0 International (CC BY 4.0),
https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage
```

Source card BibTeX proposal (not invented; verify before publication):

```bibtex
@article{lundstrom2024fedmml,
  title={Federated Multimodal Learning for Real-Time Emergency Department Triage Optimization: A Privacy-Preserving Framework Integrating Clinical Notes, Vital Signs, and Laboratory Data},
  author={Laitinen-Fredriksson Lundström-Imanov, Gustav Olaf Yunus and Dulger, Sila Burde},
  journal={Preprint submitted to Elsevier},
  year={2024},
  url={https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage}
}
```

Also record source `DOI 10.57967/hf/7825` if verified. **Do not copy source contact emails** into notes. Attribution reused in dataset card + model cards + app About + Word only after human review. `S0-11`; `not verified`.

### Personal data / consent

Source says no real patient data; all synthetic. Still no PII output. No volunteer voice. No raw audio. No patient images. No real patient data. No real data on foreign platforms. No upload. No consent invented. `ASR-LOCAL-01` not affected. `not legal advice`.

---

## 12. Access / download status

### Current blocker

- HF `gated:"auto"`.
- raw CSV request `https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/fedmml_ed_triage_dataset.csv` returned **HTTP 401**.
- no `HF_TOKEN`.
- no `HUGGING_FACE_HUB_TOKEN`.
- no `huggingface-cli` / `hf`.
- no `huggingface_hub` in `departments/big-data/.venv`.
- no token in chat/git/notes.
- raw not downloaded.
- `blocked`; `needs-human`.

### User-provided confirmation recorded but not `verified`

User says all access + licence + legal gates satisfied `(user,2026-11-30)`. This does **not** override HF HTTP 401, source terms, `01-decisions.md`, no-PII, no-real-patient-data, clinical `needs-human`, `S0-11`, not legal advice. No token was provided in chat.

### Manual download path

Save exact file to:

```text
departments/big-data/data/raw/ext-fedmml-ed-triage/fedmml_ed_triage_dataset.csv
```

Expected raw filename: `fedmml_ed_triage_dataset.csv`. No other file needed. **Do not commit secrets.** **Do not upload real data.**

### Optional shell auth outside chat

```bash
# do not paste secret in chat; shell only
export HF_TOKEN=...
curl -L --fail -H "Authorization: Bearer ${HF_TOKEN}" \
  -o departments/big-data/data/raw/ext-fedmml-ed-triage/fedmml_ed_triage_dataset.csv \
  https://huggingface.co/datasets/olaflaitinen/fedmml-ed-triage/resolve/main/fedmml_ed_triage_dataset.csv
```

or `huggingface-cli login` / `hf auth login` on that SSH host if available, then download single file. No token in repo.

---

## 13. Kaggle alternatives recorded but not equivalent

### Kaggle Triagegeist — `blocked`

- synthetic no real patient data claim
- 80,000 train rows + 20,000 test + `chief_complaints.csv` + `patient_history.csv`
- target `triage_acuity` ESI 1–5
- many extra vitals/history/outcome fields; must drop extras
- **Non-Commercial Research License; competition + academic only; redistribution prohibited; rules must be accepted** → `blocked`
- not CC-BY-4.0; `needs-human`; no random per-row; split key `patient_id` only for splitting; drop output.

### Kaggle Amazon Tropical Disease Triage Dataset (Synthetic) — `blocked` unless re-verified

- CC-BY-4.0 claim; synthetic no real patient data claim
- 105 cases; 7 tropical diseases; Portuguese Amazonian colloquial language; not Tunisian
- `caso_id`, `doenca`, `audio_transcricao`, `ground_truth` (`sintomas_formais`, `gravidade`, `duracao_sintomas`, `acoes_imediatas`)
- `doenca` diagnosis must **not** be used; not `final_label` for MedTriage-TN; not clinician `VALIDATED`
- source page must be re-read; `S0-11`; `blocked` until verified.

### Other rejected / `blocked` HF candidates

- `syntech-ai/medical-triage-500`: CC-BY-NC-4.0 → `blocked`
- `sweatSmile/medical-symptom-triage`: licence unknown → `blocked`
- `sweatSmile/medical-symptom-triage-csv`: licence unknown → `blocked`
- `cristian-untaru/symcat-medical-triage-dataset`: access/licence not verified → `blocked`
- `rohyal1/synthetic-medical-triage-edge-cases`: access/licence not verified → `blocked`
- `alanjafari/KurMed-Triage`: licence unknown; Kurdish/Persian/English not Tunisian → `blocked`
- Kaggle `Hybrid AI Triage...`: unknown licence → `blocked`
- Kaggle `rohyal1`/other synthetic triage pages seen in search: verify access + licence + no PII + no diagnosis use → `blocked` until checked.

**Prefer `FedMML` CC-BY-4.0 exact raw CSV if access can be granted.**

---

## 14. MedTriage-TN governance / source precedence

### Source precedence

`01-decisions.md` wins → `vision/datasets.md` → `vision/models.md` → `vision/med.md`. `AGENTS.md`. **No editing `vision/`.** No silent source conflict. No invented `EV#`/`A#`. `unknown` not invented. `TBD→replace`. `proposal` not `verified`. `DEFAULT` vetoable. `needs-human`. `blocked`.

### `01-decisions.md` key constraints applied

- `MedTriage-TN`; Derja/French/code-switch; doctor always in loop; study/demo prototype; not medical device; never diagnosis; no clinical deployment; no real patient data v1; no prescriptions/dosages v1.
- **Proposes, doctor decides**; wording `possible causes to discuss with a doctor` / `findings for the doctor to review`; never `you have X`; always urgency + emergency number.
- **Rules before models**; red-flag deterministic YAML clinician-reviewed no ML override; `reviewed_by pending→signed`.
- **Confidence-aware routing**; low→human; partial results valid; `EMERGENCY→SAMU 190`; `DOCTOR_REVIEW→VALIDATED`; `FAILED` manual retry.
- **Models replaceable**; adapter + registry active version; nothing hard-coded; `imaging` fixed; other slots `TBD` until G0; one adapter per slot.
- **Deterministic fusion**; no trained model; no card for fusion; thresholds `ADR-0004`.
- **Idempotent/cached**; keyed input hash + model versions + pipeline version.
- **Everything auditable**; no PII in events/logs; pseudonymous event IDs.
- **Persisted state machine** `CREATED, INPUT_READY, ASR_RUNNING, NEEDS_CONFIRMATION, TRIAGE_RUNNING, IMAGING_RUNNING, NEEDS_REUPLOAD, EMERGENCY, REPORT_PENDING, REPORT_READY, DOCTOR_REVIEW, VALIDATED, FAILED`.
- **Orchestration ordered**; red flags first/override → ASR→NLU; gatekeeper→imaging; fusion→report→doctor; outbox→Kafka.
- **OpenAPI frozen + mock**; contract tests; no hard-coded model.
- `ADR-0001` Django 5.x+DRF+JWT+Celery+Redis+PostgreSQL not Flask.
- `ADR-0008` backend **CQRS**.
- `ADR-0007` mobile RN+Expo SDK55 FSD + TDD; not relevant to dataset search.
- `ADR-0002` imaging target `blocked`.
- `ADR-0004` safety/fusion `proposal`.
- `ADR-0005` promotion Sprint 6.
- `ADR-0006` data protection.
- **TDD mandatory** for code; no code added here.
- **No real patient data; no PII/secrets/raw audio/patient images; no secrets in git; `.env` not committed; DICOM de-id + burned-in; volunteer voice local-only eval-only never uploaded; no real data on foreign platforms.**
- **Licence + attribution recorded; `S0-11`; no invented licence/provenance; `not legal advice`.**
- **SAMU 190** configurable clinician-confirmed; **197 police / 198 civil protection `needs-human`; not invented.**
- **Tunisian Organic Law No. 2004-63 (27 Jul 2004); INPDP; sensitive health data; cross-border regulated; `needs-human`.**
- **Promotion only Sprint 6 `ADR-0005`; no regression under-triage + red-flag recall; metrics+95%CI; calibration; first promotion owner; G3 ≥1 promoted + ≥1 rejected; promotion log; rejected kept.**
- **SYN-01 synthetic symptom conversations/cases; SYN-02 synthetic event stream; this external dataset is neither.**
- `KB-01` pending; public guidelines only; clinician sign.
- `ASR-LOCAL-01` volunteer voice local-only eval-only; not relevant.
- `NEG-05` `decision needed`; not relevant to triage-NLU but `needs-human` for imaging.
- **not verified**; no silent verified; no clinical/legal/licence invention; no headcount invented.

---

## 15. Big Data / Clinical AI / Development boundaries

### Big Data owns

Data platform + governance + retraining + gate mechanics + synthetic; frozen event contract; no-PII; frozen splits; leakage log; dataset cards; reproducible retraining; landing; warehouse; HBase; Spark; outbox→Kafka consumer; licence `S0-11`; steward with QA. **Not** model choice/training metrics; **not** clinical safety; **not** app event authoring; **not** steward format.

### Clinical AI / ML owns

Model slots; model choice; training/eval; calibration; metrics+95%CI; safety under-triage + red-flag recall; model cards; adapter wiring; `reviewed_by` pending→signed; no promotion without human + Sprint 6 gate + Big Data rejected/promoted registry. **This dataset does not choose a model.**

### Clinical Safety / Compliance owns

Clinical safety; wording; no diagnosis; no prescriptions/dosages; `reviewed_by`; red-flag YAML; `KB-01`; `SAMU 190`; legal/INPDP `needs-human`; not legal advice. **No clinical sign-off by agent.**

### Development owns

Django CQRS; frozen contract; app events; outbox→Kafka; audit; PostgreSQL; Redis; Celery; OpenAPI + mock; no PII; no hard-coded model; not model pick. **Backend lifecycle later; unknown fields.**

### QA DevOps Docs owns

CI; no-PII; no-secrets; contract tests; docs/OpenAPI/ADR current; register steward `DATASETS`+`MODELS`; `S0-11`; `TBD`→replace; `DEFAULT` veto; safety non-regression. **No silently verified.**

---

## 16. Later backend lifecycle (not started; `unknown`/`TBD`)

This cleaned external dataset is **not** the future MedTriage-TN retraining source. Later data comes from **Development/backend frozen event contract v1**; not Kaggle/HF.

### Frozen event contract v1

- `schemas/events/*.schema.json`
- `schema_version=1.0`
- `event_type` `FUSION_RESULT` / `DOCTOR_VALIDATED`
- `assert_no_pii`
- pseudonymous only
- `subject_id`, `case_id`, `doctor_id` pseudonymous; **not** patient id
- `event_id`, `correlation_id`
- `emitted_at`, `reviewed_at`
- `source`
- `model_versions`, `pipeline_version`, `model_name`, `model_version`
- `validation_state`
- `reviewed_by`
- `imaging`
- `VALIDATED` retraining pool
- `DOCTOR_REVIEW→VALIDATED`
- `EMERGENCY→SAMU 190`
- no PII; no raw audio/patient images; no secrets; no silent drop; rejected + DLQ; no silent failure; idempotent consumers; no app→Kafka; transactional outbox→Kafka.
- no real patient data; no diagnosis; no prescriptions/dosages v1; not verified.

### Retraining row expectations

`schemas/retraining/retraining-row.schema.json`:

- `event_id`
- `case_id`
- `subject_id`
- `doctor_id` nullable pseudonymous
- `emitted_at`
- `split_key`
- `split` `train`/`validation`/`test`
- `label` clinician-verified final label; **not invented**
- `original_prediction`
- `corrections`
- `was_corrected`
- `model_versions`
- `pipeline_version`
- `source_id`
- `synthetic`
- `no_real_patient_data`
- no PII

### Manifest expectations

`schemas/retraining/retraining-manifest.schema.json`:

- `data_version`
- `split_protocol`
- `seed`
- `config`
- `command`
- `environment`
- `model_versions`
- `pipeline_version`
- `metrics` optional
- `leakage_report`
- `synthetic=true`
- `no_real_patient_data=true`
- `notes`
- not re-runnable→not registered; not verified.

### Unknown `needs-human`

- backend source names
- pseudonymization scheme
- `final_label` schema
- `corrections` schema
- `original_prediction` schema
- `model_versions` keys
- `model_version` source
- `pipeline_version` source
- signature semantics
- outbox + DLQ
- no PII
- no secrets
- OpenAPI + mock
- contacts
- named owners `unknown`
- **not verified**

### CQRS + event flow

**Commands** mutate via handlers + domain validation + invariants; business tasks not low-level updates; possibly Celery + outbox→Kafka. **Queries** read-only DTOs/projections; no domain logic. Separate read/write models; eventual consistency; idempotent consumers. `VALIDATED` + doctor labels + corrections → Spark retraining dataset; reproducible; gated promotion. Not simple CRUD claim; no implementation here.

### Spark / warehouse

Spark Structured Streaming + Spark batch; Kafka; HDFS Parquet; HBase `predictions` + `feedback`; PostgreSQL app state not Big Data-owned; raw immutable; staging conformed/dedup; marts grain; no fan-out; no silent stale; no silent failure; reconciliation; `unknown`; `TBD`. `lite` fallback. No production verification.

### Promotion

**No promotion here.** Only Sprint 6 `ADR-0005`; no regression under-triage + red-flag recall; no real patient data; no PII; no clinical/legal invention; metrics+95%CI; calibration; safety non-regression; `reviewed_by`; clinical + legal + licence `needs-human`; first promotion owner `needs-human`; G0/G2/G3; G3 ≥1 promoted + ≥1 rejected; `needs-human`; `not verified`; `DEFAULT` veto.

---

## 17. MedTriage-TN source artifacts

- `AGENTS.md`
- `01-decisions.md`
- `00-project-overview.md`
- `vision/med.md`
- `vision/datasets.md`
- `vision/models.md`
- `departments/big-data/Big Data.md`
- `departments/big-data/README.md`
- `departments/big-data/docs/dataset-cards/SYN-01.md`
- `departments/big-data/docs/dataset-cards/SYN-02.md`
- `departments/big-data/docs/dataset-cards/EXT-FEDMML-ED-TRIAGE.md`
- `departments/big-data/docs/dataset-cards/EXT-FEDMML-ED-TRIAGE-SEARCH.md`
- `departments/big-data/docs/leakage-log.md`
- `departments/big-data/docs/governance.md`
- `departments/big-data/schemas/events/*.schema.json`
- `departments/big-data/schemas/retraining/retraining-row.schema.json`
- `departments/big-data/schemas/retraining/retraining-manifest.schema.json`
- `departments/big-data/schemas/synthetic/SYN-01.schema.json`
- `departments/big-data/schemas/synthetic/SYN-02.schema.json`
- `departments/big-data/scripts/check_no_pii.py`
- `departments/big-data/scripts/gen_syn01.py`
- `departments/big-data/scripts/gen_syn02.py`
- `.opencode/skills/data-scientist/scripts/profile_data.py`
- `.opencode/skills/data-scientist/scripts/baseline_model.py`
- `.opencode/skills/data-scientist/checklists/data-quality.md`
- `.opencode/skills/data-scientist/checklists/leakage.md`
- `_project/registers/decisions.md`
- `_project/state.md`
- `docs/adr/ADR-0001*.md`, `ADR-0002*.md`, `ADR-0004*.md`, `ADR-0005*.md`, `ADR-0006*.md`, `ADR-0007*.md`, `ADR-0008*.md`

---

## 18. Search keywords for finding this dataset

`FedMML`, `FedMML Emergency Department Triage Dataset`, `fedmml-ed-triage`, `olaflaitinen/fedmml-ed-triage`, `fedmml_ed_triage_dataset.csv`, `Emergency Severity Index`, `ESI`, `ESI-1`, `ESI-2`, `ESI-3`, `ESI-4`, `ESI-5`, `triage_acuity`, `medical-triage`, `emergency-medicine`, `clinical decision support`, `clinical-notes`, `chief_complaint`, `clinical_notes`, `vital signs`, `laboratory values`, `synthetic emergency department encounters`, `no real patient data`, `privacy-preserving`, `federated learning`, `multimodal`, `CC BY 4.0`, `cc-by-4.0`, `gated auto`, `87234`, `87,234`, `Denmark`, `Turkey`, `Latvia`, `English`, `site-based split`, `temporal split`, `random stratified`, `MedTriage-TN`, `EXT-FEDMML-ED-TRIAGE`, `S0-11`, `blocked`, `needs-human`, `not verified`, `not medical device`, `never diagnosis`, `DOCTOR_REVIEW→VALIDATED`, `EMERGENCY→SAMU 190`, `SAMU 190`, `reviewed_by`, `KB-01`, `ADR-0002`, `ADR-0005`, `frozen event contract v1`, `schema_version=1.0`, `FUSION_RESULT`, `DOCTOR_VALIDATED`, `VALIDATED`, `CQRS`, `outbox→Kafka`, `Spark`, `HDFS Parquet`, `HBase`, `SYN-01`, `SYN-02`, `no PII`, `no secrets`, `synthetic-only`.
