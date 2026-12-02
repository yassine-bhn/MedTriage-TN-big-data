from metriage_data.storage import HBaseLite, ParquetWarehouse, PREDICTIONS_TABLE, FEEDBACK_TABLE
from metriage_data.streaming import stream_events_to_warehouse, read_jsonl, write_jsonl
from metriage_data.synthetic import generate_syn02


def test_streaming_dedup_rejected_no_pii(tmp_path):
    events = generate_syn02(10, seed=2)
    # add a duplicate + an invalid event
    dup = dict(events[0])
    invalid = {"event_type": "FUSION_RESULT", "schema_version": "1.0"}  # missing required
    pii_ev = dict(events[0], event_id="pii-evt-1", patient_name="John Doe", email="john@example.com")
    warehouse = ParquetWarehouse(tmp_path / "warehouse")
    hbase = HBaseLite(tmp_path / "hbase")
    res = stream_events_to_warehouse(events + [dup, invalid, pii_ev], warehouse=warehouse, hbase=hbase,
                                     landing_dir=tmp_path / "landing", rejected_dir=tmp_path / "rejected")
    assert res.duplicates >= 1
    assert res.rejected >= 2
    assert res.rejected_path and (tmp_path / "rejected" / "rejected.jsonl").exists()
    rej_txt = (tmp_path / "rejected" / "rejected.jsonl").read_text(encoding="utf-8")
    assert "row_fingerprint" in rej_txt
    assert "John Doe" not in rej_txt and "john@example.com" not in rej_txt
    assert hbase.count(PREDICTIONS_TABLE) >= 1
    assert hbase.count(FEEDBACK_TABLE) >= 0
    # warehouse parquet written
    assert warehouse.read_table("fusion_result")
    # no PII anywhere
    assert not any(b"email" in p.read_bytes().lower() for p in (tmp_path / "warehouse").rglob("*.parquet"))


def test_hbase_put_get_scan(tmp_path):
    h = HBaseLite(tmp_path)
    h.put(PREDICTIONS_TABLE, "k1", {"urgency": "ROUTINE", "subject_id": "pseudo"})
    h.put(PREDICTIONS_TABLE, "k2", {"urgency": "URGENT"})
    assert h.get(PREDICTIONS_TABLE, "k1")["urgency"] == "ROUTINE"
    assert h.count(PREDICTIONS_TABLE) == 2
    assert len(list(h.scan(PREDICTIONS_TABLE))) == 2


def test_parquet_warehouse_roundtrip(tmp_path):
    w = ParquetWarehouse(tmp_path)
    w.write_partition("fusion_result", "event_type=FUSION_RESULT", [{"a": 1, "b": {"x": 2}}, {"a": 3, "b": {"y": 4}}])
    rows = w.read_table("fusion_result")
    assert len(rows) == 2


def test_jsonl_roundtrip(tmp_path):
    p = tmp_path / "e.jsonl"
    write_jsonl(p, [{"a": 1}, {"b": 2}])
    assert list(read_jsonl(p)) == [{"a": 1}, {"b": 2}]
