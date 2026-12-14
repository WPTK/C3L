"""Check grammar/c3l.abnf and its copy in the spec.

The grammar is translated to a regular expression by hand below. The checks do not
depend on any ABNF library.
"""

import json
import re
from pathlib import Path

import c3l

ROOT = Path(__file__).resolve().parent.parent
ABNF = ROOT / "grammar" / "c3l.abnf"
SPEC = ROOT / "spec" / "c3l.bs"
VECTORS = ROOT / "vectors" / "c3l-vectors.json"

# Hand translation of grammar/c3l.abnf. Each line is one rule; DIGIT is [0-9].
NONZERO_DIGIT = "[1-9]"
ONE_DIGIT = NONZERO_DIGIT
TWO_DIGIT = NONZERO_DIGIT + "[0-9]"
LOW_HUNDREDS = "[12][0-9][0-9]"
MID_HUNDREDS = "3[0-4][0-9]"
TOP_SCORE = "350"
SCORE = f"(?:{ONE_DIGIT}|{TWO_DIGIT}|{LOW_HUNDREDS}|{MID_HUNDREDS}|{TOP_SCORE})"
C3L_STRING = re.compile(f"{SCORE}/350")


def read(path):
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def matches(text):
    # fullmatch, and no re.ASCII needed: every class above is an explicit ASCII range.
    return C3L_STRING.fullmatch(text) is not None


def test_regex_matches_exactly_the_350_serializations():
    expected = {c3l.serialize(score) for score in range(1, 351)}
    assert len(expected) == 350
    # Every candidate numerator from 0 to 9999.
    accepted = {
        text
        for text in (f"{n}/350" for n in range(0, 10000))
        if matches(text)
    }
    assert accepted == expected


def test_regex_rejects_the_reject_vectors():
    cases = json.loads(read(VECTORS))["parse"]
    for case in cases:
        assert matches(case["input"]) == ("score" in case), case["input"]


def test_regex_agrees_with_the_parser():
    for text in ("267/350", "0267/350", "267/350\n", "350/350", "351/350", "/350", ""):
        try:
            c3l.parse(text)
            parsed = True
        except c3l.C3LError:
            parsed = False
        assert matches(text) == parsed, text


def test_grammar_file_defines_the_rules_the_regex_translates():
    text = read(ABNF)
    rules = {
        "c3l-string": 'score "/" denominator',
        "denominator": "%x33.35.30",
        "one-digit": "nonzero-digit",
        "two-digit": "nonzero-digit DIGIT",
        "low-hundreds": "%x31-32 DIGIT DIGIT",
        "mid-hundreds": "%x33 %x30-34 DIGIT",
        "top-score": "%x33.35.30",
        "nonzero-digit": "%x31-39",
    }
    for name, body in rules.items():
        pattern = rf"^{re.escape(name)}\s*=\s*{re.escape(body)}\s*(;.*)?$"
        assert re.search(pattern, text, re.MULTILINE), name
    assert re.search(
        r"^score\s*=\s*one-digit / two-digit / low-hundreds / mid-hundreds / top-score\s*$",
        text,
        re.MULTILINE,
    )


def test_spec_embeds_the_standalone_grammar():
    spec = read(SPEC)
    blocks = re.findall(r'<pre class="abnf"[^>]*>\n(.*?)</pre>', spec, re.DOTALL)
    assert len(blocks) == 1
    assert blocks[0] == read(ABNF)
