"""Streaming: Kafka (production, optional) + `lite` local stream. Frozen contract v1.

One streaming job consumes events → validate → dedup(`event_id`) → reject →
landing → warehouse (HDFS Parquet / lite local) + HBase (`predictions`/`feedback`).
No PII. No silent drop. L4 thin slice = this one job.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

from . import EVENT_DOCTOR_VALIDATED, EVENT_FUSION_RESULT
from .events import validate_event
from .storage import (
    FEEDBACK_TABLE, PREDICTIONS_TABLE, HBaseLite, ParquetWarehouse,
    feedback_rowkey, prediction_rowkey,
)

# Kafka topic names (frozen; pseudonymous; no PII).
TOPIC_FUSION = "metriage.fusion_result.v1"
TOPIC_VALIDATED = "metriage.doctor_validated.v1"
TOPIC_REJECTED = "metriage.rejected.v1"
TOPIC_DLQ = "metriage.dlq.v1"

_EVENT_TOPIC = {EVENT_FUSION_RESULT: TOPIC_FUSION, EVENT_DOCTOR_VALIDATED: TOPIC_VALIDATED}


@dataclass
class StreamResult:
    accepted: int = 0
    rejected: int = 0
    duplicates: int = 0
    rejected_path: str | None = None


def event_topic(event_type: str) -> str:
    return _EVENT_TOPIC.get(event_type, TOPIC_DLQ)


def read_jsonl(path: str | Path) -> Iterator[dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def write_jsonl(path: str | Path, rows: Iterable[dict[str, Any]], *, overwrite: bool = False) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if overwrite else "a"
    with p.open(mode, encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n")


def stream_events_to_warehouse(
    events: Iterable[dict[str, Any]],
    *,
    warehouse: ParquetWarehouse,
    hbase: HBaseLite,
    landing_dir: str | Path,
    rejected_dir: str | Path,
    seen_event_ids: set[str] | None = None,
) -> StreamResult:
    """The single streaming job (L4). Validate, dedup, route, persist. No silent drop."""
    seen = seen_event_ids if seen_event_ids is not None else set()
    res = StreamResult()
    rejected: list[dict[str, Any]] = []
    fusion_rows: list[dict[str, Any]] = []
    validated_rows: list[dict[str, Any]] = []

    landing = Path(landing_dir)
    landing.mkdir(parents=True, exist_ok=True)
    raw_landing = landing / "raw"
    raw_landing.mkdir(parents=True, exist_ok=True)

    for ev in events:
        # screen before landing/warehouse; never echo raw PII/secrets into rejected.jsonl
        try:
            validate_event(ev)
        except Exception as e:  # noqa: BLE001
            res.rejected += 1
            rejected.append({"reason": f"schema/pii: {type(e).__name__}", "row_fingerprint": _event_fingerprint(ev)})
            continue

        eid = ev["event_id"]
        if eid in seen:
            res.duplicates += 1
            continue
        seen.add(eid)

        # raw landing
        write_jsonl(raw_landing / f"{ev['event_type']}.jsonl", [ev])

        if ev["event_type"] == EVENT_FUSION_RESULT:
            row = _fusion_row(ev)
            fusion_rows.append(row)
            hbase.put(PREDICTIONS_TABLE, prediction_rowkey(ev["case_id"], ev["emitted_at"], eid), row)
        else:  # DOCTOR_VALIDATED
            row = _validated_row(ev)
            validated_rows.append(row)
            hbase.put(FEEDBACK_TABLE, feedback_rowkey(ev["case_id"], eid), row)

        res.accepted += 1

    if fusion_rows:
        warehouse.write_partition("fusion_result", "event_type=FUSION_RESULT", fusion_rows, part_name=_part(fusion_rows))
    if validated_rows:
        warehouse.write_partition("doctor_validated", "event_type=DOCTOR_VALIDATED", validated_rows, part_name=_part(validated_rows))

    if rejected:
        rdir = Path(rejected_dir)
        rdir.mkdir(parents=True, exist_ok=True)
        out = rdir / "rejected.jsonl"
        write_jsonl(out, rejected)
        res.rejected_path = str(out)

    return res


def _event_fingerprint(ev: Any) -> str:
    raw = json.dumps(ev, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _part(rows: list[dict[str, Any]]) -> str:
    import hashlib
    h = hashlib.sha256(json.dumps(rows, sort_keys=True, default=str).encode()).hexdigest()[:16]
    return f"part-{h}.parquet"


def _fusion_row(ev: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": ev["schema_version"], "event_id": ev["event_id"], "event_type": ev["event_type"],
        "emitted_at": ev["emitted_at"], "subject_id": ev["subject_id"], "case_id": ev["case_id"],
        "source": ev["source"], "model_versions": ev["model_versions"], "pipeline_version": ev["pipeline_version"],
        "urgency": ev.get("urgency"), "red_flag": ev.get("red_flag"), "specialty": ev.get("specialty"),
        "possible_conditions": ev.get("possible_conditions", []), "symptoms": ev.get("symptoms", []),
        "confidence": ev.get("confidence"), "partial": ev.get("partial"),
        "imaging_findings": ev.get("imaging_findings", []),
    }


def _validated_row(ev: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": ev["schema_version"], "event_id": ev["event_id"], "event_type": ev["event_type"],
        "emitted_at": ev["emitted_at"], "subject_id": ev["subject_id"], "case_id": ev["case_id"],
        "source": ev["source"], "model_versions": ev["model_versions"], "pipeline_version": ev["pipeline_version"],
        "doctor_id": ev["doctor_id"], "validated": ev["validated"],
        "original_prediction": ev.get("original_prediction"), "final_label": ev.get("final_label"),
        "corrections": ev.get("corrections", []), "validation_state": ev.get("validation_state", "VALIDATED"),
        "reviewed_at": ev.get("reviewed_at"),
    }


# ---------------- Kafka (production, optional; lazy import) ----------------
def kafka_produce(topic: str, events: Iterable[dict[str, Any]], *, bootstrap_servers: str = "localhost:9092") -> int:
    try:
        from kafka import KafkaProducer  # type: ignore
    except ImportError as e:
        raise RuntimeError("production Kafka requires `pip install kafka-python`") from e
    producer = KafkaProducer(bootstrap_servers=bootstrap_servers, value_serializer=lambda v: json.dumps(v).encode("utf-8"))
    n = 0
    for ev in events:
        validate_event(ev)
        producer.send(topic, ev)
        n += 1
    producer.flush()
    return n


def kafka_consume(topic: str, *, bootstrap_servers: str = "localhost:9092", group_id: str = "metriage-data",
                  max_messages: int | None = None, timeout_ms: int = 5000) -> Iterator[dict[str, Any]]:
    try:
        from kafka import KafkaConsumer  # type: ignore
    except ImportError as e:
        raise RuntimeError("production Kafka requires `pip install kafka-python`") from e
    consumer = KafkaConsumer(topic, bootstrap_servers=bootstrap_servers, group_id=group_id,
                             auto_offset_reset="earliest", enable_auto_commit=True,
                             value_deserializer=lambda b: json.loads(b.decode("utf-8")), consumer_timeout_ms=timeout_ms)
    n = 0
    for msg in consumer:
        yield msg.value
        n += 1
        if max_messages is not None and n >= max_messages:
            break
    consumer.close()
