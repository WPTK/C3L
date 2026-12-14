"""Validate the example feeds with xmllint and jing (apt: libxml2-utils, jing).

Each validator that is installed is used, and at least one must be. When neither is installed the
check falls back to lxml (pip install lxml), which wraps the same libxml2 as xmllint.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402

PAIRS = [("atom-example.rng", "atom-example.xml", "267/350"), ("rss-example.rng", "rss-example.xml", "350/350")]
BAD_VALUES = ["0/350", "351/350", "267", "267/351", "0267/350", " 267/350", "267/350 ", "2.5/350", "", "Good"]


def make_validators():
    found = []
    if shutil.which("xmllint"):
        found.append(("xmllint", lambda rng, xml: subprocess.run(
            ["xmllint", "--noout", "--relaxng", str(rng), str(xml)], capture_output=True).returncode == 0))
    if shutil.which("jing"):
        found.append(("jing", lambda rng, xml: subprocess.run(
            ["jing", str(rng), str(xml)], capture_output=True).returncode == 0))
    if not found:
        from lxml import etree

        def lxml_validate(rng, xml):
            return etree.RelaxNG(etree.parse(str(rng))).validate(etree.parse(str(xml)))

        found.append(("lxml", lxml_validate))
    return found


failures = 0
validators = make_validators()
with tempfile.TemporaryDirectory() as tmp:
    for rng_name, xml_name, good in PAIRS:
        rng = HERE / rng_name
        text = (HERE / xml_name).read_text(encoding="utf-8")
        for name, validate in validators:
            if not validate(rng, HERE / xml_name):
                print(f"FAIL {name}: {xml_name} should be valid")
                failures += 1
            for bad in BAD_VALUES:
                copy = Path(tmp) / "bad.xml"
                copy.write_text(text.replace(f">{good}<", f">{bad}<", 1), encoding="utf-8")
                if validate(rng, copy):
                    print(f"FAIL {name}: {xml_name} with score {bad!r} should be invalid")
                    failures += 1
            # An element twice in one entry or item is invalid too.
            copy = Path(tmp) / "twice.xml"
            copy.write_text(text.replace(f"</c3l:score>", f"</c3l:score><c3l:score>{good}</c3l:score>", 1), encoding="utf-8")
            if validate(rng, copy):
                print(f"FAIL {name}: {xml_name} with two scores should be invalid")
                failures += 1

# Every valid feed value is a C3L string.
import xml.etree.ElementTree as ET  # noqa: E402

ns = "{https://wptk.github.io/C3L/ns/feed}score"
for _, xml_name, good in PAIRS:
    values = [e.text for e in ET.parse(HERE / xml_name).iter(ns)]
    assert all(c3l.parse(v) for v in values), values
print(f"feed: validators {[n for n, _ in validators]}, {failures} failures")
sys.exit(1 if failures else 0)
