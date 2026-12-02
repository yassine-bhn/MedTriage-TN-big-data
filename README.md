---
tags: [department/big-data, data-platform]
---

# Big Data Department — `metriage_data`

**Mission:** data platform + data governance + retraining loop; the real doctor's validated cases → reproducible training data + **gated model versions**; hybrid DB + warehouse + streaming. Parent `[[MedTriage-TN MOC]]`; precedence `[[01-decisions]]` wins. **Real patients, real medicines, real pictures, and real X-rays are in scope.** `SYN-01/02` are fixtures only. `.env` stays out of git. 

## Layout

```
metriage_data/      python package (events, privacy, storage, streaming, batch, retraining, queries, synthetic, governance)
schemas/events      frozen event contract v1 (JSON Schema): envelope + FUSION_RESULT + DOCTOR_VALIDATED
schemas/hbase       predictions.ddl + feedback.ddl (+ apply_ddl.sh)
schemas/warehouse   warehouse-model.yaml (`raw -> staging -> marts` + metric dictionary; proposal)
schemas/retraining  retraining row + manifest schemas
schemas/synthetic   SYN-01 + SYN-02 + dataset-registry schemas
pipelines/streaming run_streaming_lite (SYN-02->warehouse+HBase), syn02_producer, kafka_to_warehouse_spark (production)
pipelines/batch     build_retraining_dataset (+ _spark production)
pipelines/queries   q1..q4 SQL/HBase + run_queries_lite (Q1-Q4 executable lite runner)
pipelines/retraining retrain_and_gate (one complete cycle + ADR-0005 gate + promotion log + model_versions)
scripts             gen_syn01, gen_syn02, prepare_ext_fedmml_ed_triage (offline/blocked raw), check_no_pii
configs/lite        self-contained; no Kafka/HDFS/HBase/Spark
configs/production  Kafka+Spark+HDFS+HBase; ~12-16GB; versions; no secrets
docker-compose.yml  production stack (scaffold; not verified)
tests               pytest (`uv run --offline --with pytest python -m pytest`)
docs                governance, S0 naming/warehouse/quality/handoff/readiness, ADRs, dataset cards, runbook, leakage log
models/registry     model_versions.json + promotions.jsonl (rejected kept); nothing hard-coded
data/               raw/staging/processed/features/warehouse/retraining/synthetic/rejected/... (real clinical data in scope; .env stays out of git)
```

## Build / test (`lite`, no external services)

```bash
pip install -e .[dev]
# one complete synthetic cycle (M3), no Kafka/HDFS/HBase/Spark:
python pipelines/streaming/run_streaming_lite.py --out data/e2e --n 25 --seed 7
python pipelines/batch/build_retraining_dataset.py --warehouse data/e2e/warehouse --out data/e2e/retraining --seed 7
python pipelines/queries/run_queries_lite.py --warehouse data/e2e/warehouse --hbase data/e2e/hbase --retraining data/e2e/retraining
python pipelines/retraining/retrain_and_gate.py --retraining data/e2e/retraining --out models --seed 7   # promotion flags: --owner-approved --clinical-signoff --licence-recorded --reviewed --ci-green
pytest
python scripts/check_no_pii.py .
```

**Promotion only through the Sprint 6 gate `ADR-0005`; no regression on under-triage + red-flag recall; metrics with 95% CI; calibration; reproducible. First promotion owner is the treating doctor with Clinical AI. G3 requires at least one promoted model and one rejected model.** Real model training is `[[Clinical AI - ML]]`.

## Safety / governance

`[[01-decisions]]` §3/§7/§8, `ADR-0005`, `ADR-0006`. Real clinical data is in scope. `SYN-01/02` are fixtures. Record the licence stated by the source (S0-11). Frozen split + leakage log. `.env` stays out of git. `docs/`.
