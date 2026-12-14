"""Check cddl/c3l.cddl and its JSON examples without a CDDL library.

The .regexp patterns are read from the CDDL file and tested. The examples are
checked by a small validator that follows the CDDL rules by hand.
"""

import json
import re
from pathlib import Path

import pytest

import c3l

CDDL = Path(__file__).resolve().parent.parent / "cddl"
SCHEMA = (CDDL / "c3l.cddl").read_bytes().decode("utf-8").replace("\r\n", "\n")


def regexp_of(rule):
    match = re.search(rf'^{rule} = tstr \.regexp "([^"]+)"$', SCHEMA, re.MULTILINE)
    assert match, rule
    # CDDL .regexp is XSD syntax and is anchored; the patterns here use only
    # constructs that mean the same in Python, so fullmatch is equivalent.
    return re.compile(match.group(1))


STRING = regexp_of("c3l-string")
DATE = regexp_of("c3l-date")
BANDS = set(re.search(r"^c3l-band = (.*)$", SCHEMA, re.MULTILINE).group(1).replace('"', "").split(" / "))


def test_string_pattern_matches_exactly_the_350_serializations():
    accepted = {
        f"{n}/350" for n in range(0, 10000) if STRING.fullmatch(f"{n}/350")
    }
    assert accepted == {c3l.serialize(w) for w in range(1, 351)}


def test_string_pattern_agrees_with_the_reject_vectors():
    vectors = json.loads(
        (CDDL.parent / "vectors" / "c3l-vectors.json").read_bytes().decode("utf-8")
    )
    for case in vectors["parse"]:
        assert bool(STRING.fullmatch(case["input"])) == ("score" in case), case["input"]


def test_bands_and_score_range_match_the_implementation():
    assert BANDS == set(c3l.BANDS)
    assert "c3l-score = 1..350" in SCHEMA


def valid_string(value):
    return isinstance(value, str) and STRING.fullmatch(value) is not None


def valid_rating(value):
    if not isinstance(value, dict):
        return False
    allowed = {"title", "score", "band", "date", "review"}
    if not {"title", "score"} <= value.keys() or not value.keys() <= allowed:
        return False
    score = value["score"]
    if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 350:
        return False
    date_ok = "date" not in value or (
        isinstance(value["date"], str) and DATE.fullmatch(value["date"]) is not None
    )
    return (
        isinstance(value["title"], str)
        and value.get("band", "Poor") in BANDS
        and isinstance(value.get("review", ""), str)
        and date_ok
    )


EXAMPLES = sorted((CDDL / "examples").glob("*.json"))


def test_examples_exist():
    names = [p.name for p in EXAMPLES]
    assert sum("-valid-" in n for n in names) >= 5
    assert sum("-invalid-" in n for n in names) >= 5


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example(path):
    value = json.loads(path.read_bytes().decode("utf-8"))
    check = valid_rating if path.name.startswith("rating-") else valid_string
    assert check(value) is ("-valid-" in path.name)
