# Runbook — Big Data (lite + production)

## `lite` (local development, no cluster)

See README. Fixture cycle (`run_streaming_lite.py`, `build_retraining_dataset.py`, `run_queries_lite.py`, `retrain_and_gate.py`). `pytest`. Real clinical files are valid input when they are in the data directories. `.env` stays out of git.

## `production` (Kafka + Spark + HDFS + HBase; ~12–16 GB; `.env` not committed)

1. `docker compose --profile production up` (confirm versions).
2. `schemas/hbase/apply_ddl.sh` (create `predictions`, `feedback`).
3. App outbox → Kafka (`[[Development]]`); doctor `VALIDATED` events enter the retraining pool. `pipelines/streaming/syn02_producer.py` is the fixture producer.
4. `spark-submit pipelines/streaming/kafka_to_warehouse_spark.py ...` (Structured Streaming → HDFS Parquet + HBase; checkpoint; idempotent `event_id`; rejected/DLQ).
5. `pipelines/batch/build_retraining_dataset.py` (or `_spark`) → reproducible dataset + leakage log + manifest. Real doctor-validated cases are the training source.
6. `pipelines/retraining/retrain_and_gate.py` → **`ADR-0005` gate** + promotion log + `model_versions`. The treating doctor with Clinical AI is the promotion owner.
7. Queries `pipelines/queries/*`.

## Boundary

Big Data owns the pipeline, governance, and gate. `[[Clinical AI - ML]]` owns the model. `[[Clinical Safety Compliance]]` owns wording and the doctor's signature. `[[Development]]` owns the contract, app, and audit. `[[QA DevOps Docs]]` owns steward format, CI, and DoD. `[[01-decisions]]`.
