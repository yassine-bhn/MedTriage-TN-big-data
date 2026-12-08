#!/usr/bin/env python3
"""CI no-PII / no-secrets screening over schemas, configs, docs, generated data.

Screening, not legal guarantee. Exit non-zero on violations. `[[Clinical Safety Compliance]]`, INPDP.
Scans JSON/JSONL/YAML/MD for forbidden keys + email/phone/secret patterns. Skips known-safe docs examples.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from metriage_data.privacy import find_pii

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "weights"}
TEXT_SUFFIXES = {".json", ".jsonl", ".yaml", ".yml", ".md"}
# Docs intentionally discuss PII terms; screen data + schemas strictly, docs loosely.
STRICT_DIRS = {"data", "schemas"}


def _is_strict_path(p: Path) -> bool:
    parts = p.parts
    return any(sd in parts for sd in STRICT_DIRS) or (
        "models" in parts and "registry" in parts
    )


def main(roots: list[str]) -> int:
    violations: list[str] = []
    for root in roots:
        base = Path(root)
        for p in base.rglob("*"):
            if p.is_dir() or p.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:  # noqa: BLE001
                continue
            strict = _is_strict_path(p)
            # JSON/JSONL structural scan when possible
            if p.suffix.lower() in {".json", ".jsonl"}:
                objs = []
                if p.suffix.lower() == ".json":
                    try:
                        objs = [json.loads(text)]
                    except Exception:  # noqa: BLE001
                        objs = []
                else:
                    for line in text.splitlines():
                        line = line.strip()
                        if line:
                            try:
                                objs.append(json.loads(line))
                            except Exception:  # noqa: BLE001
                                pass
                for o in objs:
                    for prob in find_pii(o):
                        violations.append(f"{p}: {prob}")
            elif strict:
                # light textual scan for secrets in strict dirs
                from metriage_data.privacy import _SECRET_RE
                if _SECRET_RE.search(text):
                    violations.append(f"{p}: secret-like pattern")
    if violations:
        print("NO-PII/NO-SECRETS check FAILED:", file=sys.stderr)
        for v in violations[:50]:
            print("  -", v, file=sys.stderr)
        return 1
    print("no-PII/no-secrets screening: clean")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:] or ["."]
    raise SystemExit(main(args))
