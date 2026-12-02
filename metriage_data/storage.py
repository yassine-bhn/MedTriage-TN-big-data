"""Storage abstractions: HDFS Parquet warehouse + HBase. `lite` local; `production` hooks.

- Warehouse: Parquet. `lite` local FS. `production` HDFS path (`hdfs://...`) via Spark/hdfs lib (documented; not required for lite).
- HBase `lite`: local JSON-Lines keyed store (one file per table). `production`: happybase (optional) — same `put/get/scan` API.
No PII. Pseudonymous keys only.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, Iterator

import pyarrow as pa
import pyarrow.parquet as pq

from .privacy import assert_no_pii


# ---------------- Warehouse (Parquet) ----------------
class ParquetWarehouse:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def write_partition(self, table: str, partition: str, rows: list[dict[str, Any]], part_name: str = "part-0.parquet") -> Path:
        for r in rows:
            assert_no_pii(r)
        d = self.root / table / f"partition={partition}"
        d.mkdir(parents=True, exist_ok=True)
        path = d / part_name
        table_pa = pa.Table.from_pylist(_normalize(rows)) if rows else pa.table({})
        pq.write_table(table_pa, path)
        return path

    def read_table(self, table: str) -> list[dict[str, Any]]:
        base = self.root / table
        if not base.exists():
            return []
        rows: list[dict[str, Any]] = []
        for p in sorted(base.rglob("*.parquet")):
            rows.extend(pq.read_table(p).to_pylist())
        return rows


def _normalize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parquet needs uniform schema; json-encode nested/None-heavy values safely."""
    keys: list[str] = []
    for r in rows:
        for k in r.keys():
            if k not in keys:
                keys.append(k)
    out = []
    for r in rows:
        nr = {}
        for k in keys:
            v = r.get(k)
            nr[k] = _jsonify(v)
        out.append(nr)
    return out


def _jsonify(v: Any) -> Any:
    if v is None or isinstance(v, (bool, int, float, str)):
        return v
    return json.dumps(v, sort_keys=True, ensure_ascii=False)


# ---------------- HBase ----------------
PREDICTIONS_TABLE = "predictions"
FEEDBACK_TABLE = "feedback"

_PREDICTIONS_P_KEYS = frozenset({
    "urgency", "red_flag", "red_flag_rules_fired", "specialty",
    "possible_conditions", "symptoms", "confidence", "partial",
})
_PREDICTIONS_IMAGING_KEYS = frozenset({"imaging_findings"})
_FEEDBACK_D_KEYS = frozenset({
    "validated", "doctor_id", "original_prediction", "final_label",
    "validation_state", "reviewed_at",
})
_FEEDBACK_CORR_KEYS = frozenset({"corrections", "was_corrected"})


def column_family_for(table: str, key: str) -> str:
    """Map column name to its DDL column family (`schemas/hbase/*.ddl`)."""
    if table == PREDICTIONS_TABLE:
        if key in _PREDICTIONS_P_KEYS:
            return "p"
        if key in _PREDICTIONS_IMAGING_KEYS:
            return "imaging"
        return "meta"
    if table == FEEDBACK_TABLE:
        if key in _FEEDBACK_D_KEYS:
            return "d"
        if key in _FEEDBACK_CORR_KEYS:
            return "corr"
        return "meta"
    return "meta"


# HBase column families (schemas/hbase/*.ddl). `meta`, `p`, `imaging`, `d`, `corr`.
def prediction_rowkey(case_id: str, emitted_at: str, event_id: str) -> str:
    # pseudonymous; reversed-timestamp for recency ordering would go here; keep simple+stable.
    return f"{case_id}#{emitted_at}#{event_id}"


def feedback_rowkey(case_id: str, event_id: str) -> str:
    return f"{case_id}#{event_id}"


class HBaseLite:
    """Local keyed store; same put/get/scan as production adapter."""

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def _table_file(self, table: str) -> Path:
        return self.root / f"{table}.jsonl"

    def put(self, table: str, rowkey: str, data: dict[str, Any]) -> None:
        assert_no_pii(data)
        rec = {"rowkey": rowkey, "data": data}
        with self._table_file(table).open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True, ensure_ascii=False) + "\n")

    def get(self, table: str, rowkey: str) -> dict[str, Any] | None:
        for r in self.scan(table):
            if r["rowkey"] == rowkey:
                return r["data"]
        return None

    def scan(self, table: str) -> Iterator[dict[str, Any]]:
        p = self._table_file(table)
        if not p.exists():
            return
        with p.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)

    def count(self, table: str) -> int:
        return sum(1 for _ in self.scan(table))

    def prefix_scan(self, table: str, prefix: str, *, limit: int = 50) -> list[dict[str, Any]]:
        matches = [r for r in self.scan(table) if str(r.get("rowkey", "")).startswith(prefix)]
        matches.sort(key=lambda r: str(r.get("rowkey", "")), reverse=True)
        return matches[:limit]


class HBaseThrift:
    """PRODUCTION HBase adapter (happybase, optional). Same put/get/scan API as HBaseLite.

    `pip install metriage-data[hbase]`. No PII. pseudonymous keys. NOT used in `lite`.
    """

    def __init__(self, host: str = "localhost", port: int = 9090, table_prefix: str = ""):
        try:
            import happybase  # type: ignore
        except ImportError as e:
            raise RuntimeError("production HBase requires `pip install metriage-data[hbase]`") from e
        self._happybase = happybase
        self.connection = happybase.Connection(host, port=port)
        self.table_prefix = table_prefix

    def _table(self, table: str):  # noqa: ANN001
        name = (self.table_prefix + table).encode("utf-8")
        return self.connection.table(name)

    def put(self, table: str, rowkey: str, data: dict[str, Any]) -> None:
        assert_no_pii(data)
        t = self._table(table)
        flat = {
            f"{column_family_for(table, k)}:{k}".encode(): json.dumps(v, ensure_ascii=False, default=str).encode("utf-8")
            for k, v in data.items()
        }
        t.put(rowkey.encode("utf-8"), flat)

    def get(self, table: str, rowkey: str) -> dict[str, Any] | None:
        t = self._table(table)
        row = t.row(rowkey.encode("utf-8"))
        if not row:
            return None
        out: dict[str, Any] = {}
        for k, v in row.items():
            key = k.decode().split(":", 1)[1]
            try:
                out[key] = json.loads(v.decode())
            except Exception:  # noqa: BLE001
                out[key] = v.decode()
        return out

    def scan(self, table: str):  # noqa: ANN001
        t = self._table(table)
        for rowkey, data in t.scan():
            yield {"rowkey": rowkey.decode(), "data": {k.decode(): v.decode() for k, v in data.items()}}

    def count(self, table: str) -> int:
        return sum(1 for _ in self.scan(table))

    def prefix_scan(self, table: str, prefix: str, *, limit: int = 50) -> list[dict[str, Any]]:
        t = self._table(table)
        out = []
        for rowkey, data in t.scan(row_prefix=prefix.encode("utf-8"), limit=limit):
            out.append({"rowkey": rowkey.decode(), "data": {k.decode(): v.decode() for k, v in data.items()}})
        return out
