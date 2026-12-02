"""Contract & syntax tests for production Spark scripts (static AST checks; pyspark not required in lite)."""

import ast
from pathlib import Path

BD = Path(__file__).resolve().parent.parent


def test_kafka_spark_routes_invalid_to_rejected_no_silent_drop():
    src = (BD / "pipelines" / "streaming" / "kafka_to_warehouse_spark.py").read_text(encoding="utf-8")
    ast.parse(src)
    assert "/rejected" in src
    assert 'schema_version") == "1.0"' in src
    assert "FUSION_RESULT" in src and "DOCTOR_VALIDATED" in src
    assert "sha2" in src
    assert "/warehouse/doctor_validated" in src
    assert "patient_id" in src  # forbidden-key PII screening regex


def test_batch_spark_filters_validated_and_uses_sha2():
    src = (BD / "pipelines" / "batch" / "build_retraining_dataset_spark.py").read_text(encoding="utf-8")
    ast.parse(src)
    assert "VALIDATED" in src
    assert "sha2" in src
    assert "dropDuplicates" in src
    assert "isNotNull().alias(\"was_corrected\")" not in src
    assert "manifest.json" in src and "leakage_log.json" in src
