"""Check the C3L-Score examples with the http-sfv library (pip install http-sfv)."""

import json
import sys
from pathlib import Path

import http_sfv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from c3l_protocols import parse_header  # noqa: E402


def with_library(value):
    """Parse with http-sfv, then apply the C3L-Score rule. Returns (score, band) or None."""
    item = http_sfv.Item()
    try:
        item.parse(value.encode("ascii"))
    except Exception:
        return None
    raw = item.value
    if isinstance(raw, bool) or not isinstance(raw, int) or not c3l.is_valid(raw):
        return None
    band = item.params.get("band")
    if band is not None:
        if not isinstance(band, http_sfv.Token) or str(band) != c3l.band(raw):
            return None
        band = str(band)
    return raw, band


def standalone(value):
    try:
        return parse_header(value)
    except c3l.C3LError:
        return None


data = json.loads((HERE / "examples.json").read_text(encoding="utf-8"))
failures = 0
for case in data["valid"]:
    want = (case["score"], case["band"])
    for name, fn in (("http-sfv", with_library), ("standalone", standalone)):
        got = fn(case["value"])
        if got != want:
            print(f"FAIL {name}: {case['value']!r}: got {got}, want {want}")
            failures += 1
for value in data["invalid"]:
    for name, fn in (("http-sfv", with_library), ("standalone", standalone)):
        if fn(value) is not None:
            print(f"FAIL {name}: {value!r} should be rejected")
            failures += 1
print(f"http-header: {len(data['valid'])} valid, {len(data['invalid'])} invalid, {failures} failures")
sys.exit(1 if failures else 0)
