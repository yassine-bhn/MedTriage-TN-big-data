# All-Model Readiness & No-Promotion Checklist (`proposal`)

> **Precedence:** `[[01-decisions]]` wins (`§4`, `§5`, `§6`, `§8`, `ADR-0002`, `ADR-0003`, `ADR-0004`, `ADR-0005`). Big Data does **not** pick models or compute clinical training metrics (`[[Clinical AI - ML]]`). **No model is registered; no champion exists; no promotion occurs outside Sprint 6 `ADR-0005`.**

## Slot Status (`S0`)

| Slot | Status | Notes |
|---|---|---|
| `imaging` | **fixed** (`ADR-0002` `blocked`) | Imaging target (chest X-ray vs brain-MRI) `blocked`/`needs-human`; DICOM de-id + burned-in ID detection + patient/source/cluster split + ONNX + Grad-CAM + free-GPU required |
| `asr`, `gatekeeper`, `identifier_check`, `symptom_extractor`, `triage_router`, `conditions_ranker`, `bone_model_stretch` | `DEFAULT` (`TBD` until **G0**) | Vetoable proposals; names frozen only at G0; `bone_model_stretch` only after G2; `ASR-LOCAL-01` volunteer voice local-only eval-only never uploaded |
| `fusion` | deterministic (not a model) | No trained model, no model card; thresholds in `ADR-0004`; red-flag deterministic YAML overrides every ML output |

## Mandatory Registry & Promotion Gates (`vision/models.md §4` + `ADR-0005`)

- **Registered before adapter (`ADR-0003`):** `models/registry/model_versions.json` keeps `slots: {}` and `promotions.jsonl` empty in S0.
- **Required fields (`metriage_data.governance.models.REQUIRED_MODEL_REGISTRY_FIELDS`):** provenance (`source_url_or_commit`, `base_weights`), `licence` + `licence_attribution` (`S0-11`, `blocked` if unclear), gated status/date, `training_data_ids` + version/hash + `dataset_card_path`, `split_protocol` + `leakage_log`, reproducible `training_command`/`config`/`seed`/`hardware`/`session`/`environment`, `metrics_with_95ci` + `calibration` + `safety_metrics_under_triage_rate` + `safety_metrics_red_flag_recall` + `safety_non_regression`, non-diagnostic `intended_use`/`out_of_scope_use`/`known_limitations`, `model_card_path`, and human gates (`reviewed_by`, `clinical_signoff`, `legal_licence_signoff`, `owner`, `needs_human`).
- **Sprint-6 Gate (`ADR-0005`):** no regression on under-triage rate + red-flag recall; CI green; `>=1` review; no PII/secrets/real patient data; `first_promotion_owner_required=true`; **G3** requires `>=1` promoted and `>=1` rejected (rejected candidates retained in `promotions.jsonl`).
