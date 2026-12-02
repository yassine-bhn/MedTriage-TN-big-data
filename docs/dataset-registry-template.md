# Synthetic-Only Dataset Governance & Registry Template (`proposal`)

> **Canonical register:** `vision/datasets.md` (`[[QA DevOps Docs]]` steward keeps format). `vision/` is **unchanged**. This template governs proposed Big Data entries (`S0-11`, `01-decisions §7`). **No real patient data; no PII; not legal advice; nothing `verified`.**

## Required Fields (`schemas/synthetic/dataset-registry.schema.json`)

| Field | Rule |
|---|---|
| `dataset_id` | Stable ID (`SYN-01`, `SYN-02`, or `EXT-*`) |
| `dataset_version` | Canonical sha256 or seeded version string (`TBD` forbidden for active runs) |
| `data_owner` | Named owner (`unknown` / `needs-human` until assigned) |
| `licence` | Exact SPDX/source licence; unclear/unknown → `status: blocked` + `needs_human: true` |
| `licence_attribution` | Required attribution text for `DATASETS §9`, cards, app About, Word |
| `provenance` | Generator + seed + schema or source URL + fetch date |
| `status` | `candidate` → `approved` → `in-use` → `retired`, or `blocked` / `rejected` |
| `data_classification` | `synthetic` \| `public` \| `volunteer_local_eval_only` (local-only eval-only never uploaded) |
| `no_real_patient_data` | Must be `true` in v1 |
| `no_pii` | Must be `true`; `check_no_pii.py` clean |
| `split_protocol` | Patient/source/cluster frozen split; never random per-row / image-level on near-dups |
| `leakage_log` | Path to `docs/leakage-log.md` / per-run `leakage_log.json` before any metric |

## Proposed `SYN-01` & `SYN-02` Registry Summary (Unverified `candidate`)

- **`SYN-01`:** `dataset_name=synthetic_triage_cases_v1`, `data_classification=synthetic`, `no_real_patient_data=true`, `no_pii=true`, `status=candidate`, `data_owner=unknown`, `licence=Apache-2.0 (needs-human repo confirmation)`, `provenance=metriage_data.synthetic.syn01 + seed`, `dataset_card=docs/dataset-cards/SYN-01.md`.
- **`SYN-02`:** `dataset_name=synthetic_event_stream_v1`, `data_classification=synthetic`, `no_real_patient_data=true`, `no_pii=true`, `status=candidate`, `data_owner=unknown`, `licence=Apache-2.0 (needs-human repo confirmation)`, `provenance=metriage_data.synthetic.syn02 + seed`, `dataset_card=docs/dataset-cards/SYN-02.md`.
- **Prohibitions:** No real patient data; no volunteer audio upload; no real data on Kaggle/Colab/HF; no `patient_id`, `mrn`, `email`, `phone`, `name`, `address`, `dob`, `raw_audio`, `patient_image`, `dicom`, `secret`, `token`, `api_key`.
