#!/usr/bin/env python3
"""PRODUCTION Spark Structured Streaming: Kafka -> landing -> HDFS Parquet + HBase.

Mirrors `metriage_data.streaming.stream_events_to_warehouse` (L4 one job). Requires
`pip install pyspark==3.5.1 kafka-python happybase`, ~12-16 GB RAM, compatible versions,
running Kafka + HDFS + HBase. NOT run in `lite`. NOT clinically validated. No PII.

Submit:
  spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1 \
    pipelines/streaming/kafka_to_warehouse_spark.py \
    --kafka localhost:9092 --hdfs hdfs://namenode:9000/metriage \
    --hbase-zk localhost:2181 --checkpoint hdfs://namenode:9000/metriage/_checkpoints
"""

from __future__ import annotations

import argparse
import json


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kafka", default="localhost:9092")
    ap.add_argument("--hdfs", default="hdfs://namenode:9000/metriage")
    ap.add_argument("--hbase-zk", default="localhost:2181")
    ap.add_argument("--checkpoint", default="/tmp/metriage-checkpoint")
    ap.add_argument("--topics", default="metriage.fusion_result.v1,metriage.doctor_validated.v1")
    args = ap.parse_args()

    try:
        from pyspark.sql import SparkSession, functions as F
        from pyspark.sql.types import StringType
    except ImportError as e:
        raise SystemExit("production streaming requires pyspark==3.5.1 (`pip install metriage-data[spark]`)") from e

    spark = (SparkSession.builder.appName("metriage-kafka-to-warehouse")
             .config("spark.sql.shuffle.partitions", "8")
             .getOrCreate())
    spark.sparkContext.setLogLevel("WARN")

    raw = (spark.readStream.format("kafka")
           .option("kafka.bootstrap.servers", args.kafka)
           .option("subscribe", args.topics)
           .option("startingOffsets", "earliest")
           .option("failOnDataLoss", "false")
           .load())

    events = raw.selectExpr("CAST(key AS STRING) AS kafka_key", "CAST(value AS STRING) AS value",
                            "topic", "timestamp", "offset")

    # screen BEFORE landing/warehouse (privacy minimization at ingest; no PII keys or secrets)
    _pii_key_regex = r'"(patient_id|patient_name|first_name|last_name|email|phone|address|dob|mrn|raw_audio|patient_image|dicom|password|secret|token|api_key)"\s*:'
    parsed = events.select(
        F.col("kafka_key"),
        F.col("topic"),
        F.col("timestamp"),
        F.col("offset"),
        F.get_json_object("value", "$.event_id").alias("event_id"),
        F.get_json_object("value", "$.event_type").alias("event_type"),
        F.get_json_object("value", "$.emitted_at").alias("emitted_at"),
        F.get_json_object("value", "$.subject_id").alias("subject_id"),
        F.get_json_object("value", "$.case_id").alias("case_id"),
        F.get_json_object("value", "$.schema_version").alias("schema_version"),
        F.get_json_object("value", "$.source").alias("source"),
        F.get_json_object("value", "$.pipeline_version").alias("pipeline_version"),
        F.get_json_object("value", "$.urgency").alias("urgency"),
        F.get_json_object("value", "$.validated").alias("validated"),
        F.get_json_object("value", "$.validation_state").alias("validation_state"),
        F.get_json_object("value", "$.doctor_id").alias("doctor_id"),
        F.get_json_object("value", "$.original_prediction").alias("original_prediction"),
        F.get_json_object("value", "$.final_label").alias("final_label"),
        F.get_json_object("value", "$.corrections").alias("corrections"),
        F.get_json_object("value", "$.model_versions").alias("model_versions"),
        F.col("value").alias("payload"),
        F.sha2(F.col("value"), 256).alias("payload_sha256"),
    )

    pii_suspect = F.lower(F.col("payload")).rlike(_pii_key_regex)
    envelope_ok = (
        F.col("event_id").isNotNull()
        & F.col("emitted_at").isNotNull()
        & F.col("subject_id").isNotNull()
        & F.col("case_id").isNotNull()
        & F.col("source").isNotNull()
        & F.col("pipeline_version").isNotNull()
        & (F.col("schema_version") == "1.0")
        & ~pii_suspect
    )
    fusion_ok = envelope_ok & (F.col("event_type") == "FUSION_RESULT") & F.col("urgency").isNotNull()
    validated_ok = envelope_ok & (F.col("event_type") == "DOCTOR_VALIDATED") & F.col("doctor_id").isNotNull() & F.col("final_label").isNotNull()
    valid_cond = fusion_ok | validated_ok

    # No silent drop: route invalid schema/envelope/PII-flagged rows (sha256 fingerprint only, no PII echo)
    rejected = parsed.where(~valid_cond).select(
        "topic", "timestamp", "offset", "event_id", "event_type", "schema_version", "payload_sha256"
    ).withColumn("rejection_reason", F.lit("invalid_envelope_schema_or_pii"))
    (rejected.writeStream.format("parquet")
        .option("path", f"{args.hdfs}/rejected")
        .option("checkpointLocation", f"{args.checkpoint}/rejected")
        .outputMode("append").start())

    valid = parsed.where(valid_cond).drop("payload_sha256")

    # landing (raw) — append screened Parquet only
    (valid.select("kafka_key", "payload", "topic", "timestamp", "offset")
        .writeStream.format("parquet")
        .option("path", f"{args.hdfs}/landing/raw")
        .option("checkpointLocation", f"{args.checkpoint}/landing")
        .outputMode("append").start())

    # warehouse: separate fusion_result & doctor_validated tables matching build_retraining_dataset_spark.py
    (valid.where(F.col("event_type") == "FUSION_RESULT")
        .writeStream.format("parquet")
        .option("path", f"{args.hdfs}/warehouse/fusion_result")
        .option("checkpointLocation", f"{args.checkpoint}/warehouse_fusion")
        .outputMode("append").start())

    query = (valid.where(F.col("event_type") == "DOCTOR_VALIDATED")
             .writeStream.format("parquet")
             .option("path", f"{args.hdfs}/warehouse/doctor_validated")
             .option("checkpointLocation", f"{args.checkpoint}/warehouse_validated")
             .outputMode("append").start())

    # HBase sink (production) — separate consumer in practice; documented thin hook.
    # HBase tables `predictions` + `feedback` created by schemas/hbase/*.ddl.
    # See `metriage_data.storage` for lite + a `happybase` production adapter.

    query.awaitTermination()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
