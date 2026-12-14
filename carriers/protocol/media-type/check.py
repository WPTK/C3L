"""Validate the .c3l example and the invalid examples with jsonschema (pip install jsonschema)."""

import json
import sys
from pathlib import Path

import jsonschema

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "src"))

from c3l_protocols import check_record  # noqa: E402

schema = json.loads((ROOT / "schema" / "c3l-record.schema.json").read_text(encoding="utf-8"))
validator = jsonschema.Draft202012Validator(schema)
failures = 0


def schema_ok(record):
    # The schema cannot tie "serialized" to "score"; that is checked here as the README says.
    if not validator.is_valid(record):
        return False
    return "serialized" not in record or record["serialized"] == f"{record['score']}/350"


files = [(HERE / "example.c3l", True)] + [(p, False) for p in sorted((HERE / "invalid").glob("*.c3l"))]
for path, want in files:
    record = json.loads(path.read_text(encoding="utf-8"))
    for name, got in (("jsonschema", schema_ok(record)), ("standalone", check_record(record))):
        if got != want:
            print(f"FAIL {name}: {path.name}: got {got}, want {want}")
            failures += 1
print(f"media-type: {len(files)} files, {failures} failures")
sys.exit(1 if failures else 0)
