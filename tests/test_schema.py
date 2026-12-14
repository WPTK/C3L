"""Tests for schema/c3l-record.schema.json.

The examples are checked twice: by a small hand-written check of the same
constraints that uses c3l, and, when the jsonschema package is importable, by
a real JSON Schema validator.
"""

import json
import re
from pathlib import Path

import pytest

import c3l

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"
SCHEMA = json.loads((SCHEMA_DIR / "c3l-record.schema.json").read_text(encoding="utf-8"))
EXAMPLES = sorted((SCHEMA_DIR / "examples").glob("*.json"))
KNOWN_KEYS = set(SCHEMA["properties"])
DATE = re.compile(SCHEMA["properties"]["dates"]["items"]["pattern"])


def hand_check(record):
    """True if the record meets the schema's constraints, using c3l."""
    if not isinstance(record, dict) or not set(record) <= KNOWN_KEYS:
        return False
    title = record.get("title")
    if not isinstance(title, str) or title == "":
        return False
    score = record.get("score")
    if not c3l.is_valid(score):
        return False
    if "serialized" in record:
        try:
            c3l.parse(record["serialized"])
        except c3l.C3LError:
            return False
    if "band" in record and record["band"] != c3l.band(score):
        return False
    if "authors" in record:
        authors = record["authors"]
        if not isinstance(authors, list) or not authors:
            return False
        if not all(isinstance(a, str) and a for a in authors):
            return False
    if "dates" in record:
        dates = record["dates"]
        if not isinstance(dates, list) or not dates:
            return False
        if not all(isinstance(d, str) and DATE.fullmatch(d) for d in dates):
            return False
    if "review" in record and not isinstance(record["review"], str):
        return False
    return True


def test_examples_exist():
    names = [p.name for p in EXAMPLES]
    assert any(n.startswith("valid-") for n in names)
    assert any(n.startswith("invalid-") for n in names)


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example_with_hand_check(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    assert hand_check(record) == path.name.startswith("valid-")


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example_with_jsonschema(path):
    jsonschema = pytest.importorskip("jsonschema")
    validator = jsonschema.Draft202012Validator(SCHEMA)
    jsonschema.Draft202012Validator.check_schema(SCHEMA)
    record = json.loads(path.read_text(encoding="utf-8"))
    assert validator.is_valid(record) == path.name.startswith("valid-")


def test_serialized_pattern_accepts_exactly_the_valid_strings():
    pattern = re.compile(SCHEMA["properties"]["serialized"]["pattern"])
    valid = {f"{n}/350" for n in range(1, 351)}
    candidates = set(valid)
    candidates |= {f"{n}/350" for n in range(-5, 1)}
    candidates |= {f"{n}/350" for n in range(351, 1100)}
    candidates |= {f"{n:03d}/350" for n in range(1, 100)}
    candidates |= {f"{n}/{d}" for n in (1, 267, 350) for d in (35, 349, 351, 3500)}
    candidates |= {" 267/350", "267/350 ", "267 /350", "267/ 350", "267", "/350", "", "2.5/350"}
    accepted = {c for c in candidates if pattern.search(c)}
    # Python's "$" also matches before a final newline; ECMA-262 (JSON Schema) does not.
    assert accepted == valid


def test_serialized_pattern_matches_with_jsonschema():
    jsonschema = pytest.importorskip("jsonschema")
    validator = jsonschema.Draft202012Validator(SCHEMA["properties"]["serialized"])
    for n in range(1, 351):
        assert validator.is_valid(f"{n}/350")
    for text in ("0/350", "351/350", "007/350", "267/351", " 267/350", "267/350 "):
        assert not validator.is_valid(text)


def test_every_score_and_band_pair_with_jsonschema():
    jsonschema = pytest.importorskip("jsonschema")
    validator = jsonschema.Draft202012Validator(SCHEMA)
    for score in range(1, 351):
        for name in c3l.BANDS:
            record = {"title": "t", "score": score, "band": name}
            assert validator.is_valid(record) == (name == c3l.band(score)), (score, name)
