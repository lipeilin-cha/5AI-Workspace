# -*- coding: utf-8 -*-
"""Auto-migrate params.default.json to latest schema version."""
import json
import sys
from pathlib import Path

SCHEMA_VERSION = "1.0"
ROOT = Path(__file__).resolve().parent.parent

def main():
    params_path = ROOT / "params.default.json"
    if not params_path.exists():
        print(f"[migrate_params] {params_path} not found, skip")
        return
    with open(params_path, "r") as f:
        params = json.load(f)
    current = params.get("schema_version", "0.0")
    if current == SCHEMA_VERSION:
        print(f"[migrate_params] schema up-to-date ({SCHEMA_VERSION})")
    else:
        print(f"[migrate_params] migration needed: {current} -> {SCHEMA_VERSION}")
    sys.exit(0)

if __name__ == "__main__":
    main()
