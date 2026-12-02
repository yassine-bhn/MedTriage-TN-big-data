"""TDD tests for HBase prefix_scan, column-family mapping, and Q1-Q4 analytical queries."""

from pathlib import Path
import subprocess
import sys

from metriage_data.batch import frozen_split, leakage_and_dedup, validated_to_training_rows
from metriage_data.queries import (
    q1_fusion_per_day,
    q2_validation_corrections,
    q3_retraining_split,
    q4_hbase_recent_predictions,
)
from metriage_data.storage import (
    FEEDBACK_TABLE,
    PREDICTIONS_TABLE,
    HBaseLite,
    ParquetWarehouse,
    column_family_for,
)
from metriage_data.streaming import stream_events_to_warehouse
from metriage_data.synthetic import generate_syn02

BD = Path(__file__).resolve().parent.parent


def test_hbase_prefix_scan_and_column_families(tmp_path):
    assert column_family_for(PREDICTIONS_TABLE, "urgency") == "p"
    assert column_family_for(PREDICTIONS_TABLE, "imaging_findings") == "imaging"
    assert column_family_for(PREDICTIONS_TABLE, "event_id") == "meta"
    assert column_family_for(FEEDBACK_TABLE, "final_label") == "d"
    assert column_family_for(FEEDBACK_TABLE, "corrections") == "corr"

    h = HBaseLite(tmp_path / "hbase")
    h.put(PREDICTIONS_TABLE, "case-A#2026-01-01T00:00:00Z#e1", {"urgency": "ROUTINE", "case_id": "case-A"})
    h.put(PREDICTIONS_TABLE, "case-A#2026-01-01T01:00:00Z#e2", {"urgency": "EMERGENCY", "case_id": "case-A"})
    h.put(PREDICTIONS_TABLE, "case-B#2026-01-01T00:00:00Z#e3", {"urgency": "URGENT", "case_id": "case-B"})

    hits = h.prefix_scan(PREDICTIONS_TABLE, "case-A#", limit=10)
    assert len(hits) == 2
    assert all(r["rowkey"].startswith("case-A#") for r in hits)
    assert len(h.prefix_scan(PREDICTIONS_TABLE, "case-A#", limit=1)) == 1


def test_q1_to_q4_over_lite_outputs(tmp_path):
    events = generate_syn02(20, seed=7)
    wh = ParquetWarehouse(tmp_path / "warehouse")
    hb = HBaseLite(tmp_path / "hbase")
    stream_events_to_warehouse(
        events,
        warehouse=wh,
        hbase=hb,
        landing_dir=tmp_path / "landing",
        rejected_dir=tmp_path / "rejected",
    )

    val_rows = validated_to_training_rows(wh.read_table("doctor_validated"))
    deduped, _ = leakage_and_dedup(val_rows)
    split = frozen_split(deduped, seed=7)
    rt_wh = ParquetWarehouse(tmp_path / "retraining")
    for s, rows_s in split.items():
        rt_wh.write_partition("retraining", s, rows_s)

    q1 = q1_fusion_per_day(wh)
    assert q1 and sum(r["n"] for r in q1) == 20
    assert all({"day", "urgency", "n", "red_flag_n", "avg_confidence"} <= set(r) for r in q1)

    q2 = q2_validation_corrections(wh)
    assert q2 and sum(r["validated_n"] for r in q2) == len(val_rows)
    assert all(0.0 <= r["correction_rate"] <= 1.0 for r in q2)

    q3 = q3_retraining_split(rt_wh)
    assert sum(r["n"] for r in q3) == len(deduped)

    sample_case = events[0]["case_id"]
    q4 = q4_hbase_recent_predictions(hb, case_id=sample_case, limit=5)
    assert len(q4) == 1 and q4[0]["rowkey"].startswith(sample_case + "#")


def test_run_queries_lite_cli(tmp_path):
    subprocess.run(
        [sys.executable, str(BD / "pipelines/streaming/run_streaming_lite.py"), "--out", str(tmp_path / "e2e"), "--n", "12", "--seed", "7"],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [sys.executable, str(BD / "pipelines/batch/build_retraining_dataset.py"), "--warehouse", str(tmp_path / "e2e/warehouse"), "--out", str(tmp_path / "e2e/retraining"), "--seed", "7"],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
    )
    res = subprocess.run(
        [sys.executable, str(BD / "pipelines/queries/run_queries_lite.py"), "--warehouse", str(tmp_path / "e2e/warehouse"), "--hbase", str(tmp_path / "e2e/hbase"), "--retraining", str(tmp_path / "e2e/retraining")],
        cwd=BD,
        env={"PYTHONPATH": str(BD), "PATH": __import__("os").environ["PATH"]},
        check=True,
        capture_output=True,
        text=True,
    )
    assert "q1_fusion_per_day" in res.stdout and "q4_hbase_recent_predictions" in res.stdout
