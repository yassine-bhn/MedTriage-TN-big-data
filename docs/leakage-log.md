# Leakage + de-dup log (`[[datasets]] §6`, `ADR-0002`, `[[01-decisions]] §4`)

**Before any metric.** One row per check. No real patient data; synthetic. Per-run `leakage_log.json` in `data/retraining`. Checks:
1. exact duplicates by sha256 canonical fingerprint, within + across splits + sources → removed
2. near-duplicates (token-shingle Jaccard ≥ threshold; imaging: perceptual/embedding `needs-human`) across train/val/test + sources → reported
3. frozen split patient/source/cluster; never random image-level on near-dups; key assigned once → `verify_no_split_leakage`
4. source-confounding (class-by-source; single-source-class flag; source-family merge `needs-human`)
5. test not used to choose model

| Day | Check | Method | Data compared | Result | Action | Agent |
|---|---|---|---|---|---|---|
| (per run) | see `leakage_log.json` | | | | | |
