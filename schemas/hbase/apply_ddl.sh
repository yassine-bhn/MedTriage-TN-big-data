#!/usr/bin/env bash
# Apply HBase DDL. production only; `lite` doesn't need HBase. No PII. `needs-human`.
set -euo pipefail
HBASE_BIN="${HBASE_BIN:-hbase}"
SCHEMAS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Convert .ddl (CREATE 'table', {...},...) -> hbase shell. The .ddl files are already shell syntax.
"$HBASE_BIN" shell <<EOF_HBASE
$(grep -v '^--' "$SCHEMAS_DIR/predictions.ddl")
$(grep -v '^--' "$SCHEMAS_DIR/feedback.ddl")
EOF_HBASE
echo "applied predictions + feedback DDL"
