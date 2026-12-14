"""Brute-force every fact claimed under verify/, and check the sources for escape hatches.

Uses only pytest and the standard library. The eight tools under verify/ (Why3, Agda,
CBMC, Kani, Clingo, MiniZinc, SPARK, Hypothesis) state the same facts; this file checks
them with the reference implementation, so a wrong claim in any folder shows up here
without installing any of those tools.
"""

import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
VERIFY = ROOT / "verify"
SCORES = range(1, 351)
TOOLS = ["why3", "agda", "cbmc", "kani", "clingo", "minizinc", "spark", "hypothesis"]
CHANGE_SET = [w for start in (71, 141, 211, 281) for w in range(start, start + 8)]


def round_div(a, b):
    return (2 * a + b) // (2 * b)


def units(w):
    return min(20, max(1, round_div(4 * w, 70)))


def round_trip(w):
    return c3l.from_scale(c3l.quarter_stars(w), 5)


def band_no(w):
    return math.ceil(w / 70)


# ---- the facts ----

def test_p1_every_score_in_exactly_one_band():
    for w in SCORES:
        inside = [b for b in range(1, 6) if 70 * (b - 1) + 1 <= w <= 70 * b]
        assert inside == [band_no(w)] == [(w + 69) // 70]
        assert c3l.BANDS[inside[0] - 1] == c3l.band(w)


def test_p2_boundaries_and_invalid_scores():
    pairs = [(1, 1), (70, 1), (71, 2), (140, 2), (141, 3), (210, 3), (211, 4), (280, 4), (281, 5), (350, 5)]
    for w, b in pairs:
        assert band_no(w) == b
    assert not c3l.is_valid(0) and not c3l.is_valid(351)


def test_p3_parse_serialize_round_trip():
    for w in SCORES:
        assert c3l.parse(c3l.serialize(w)) == w
        text = c3l.serialize(w)
        digits = text.split("/")[0]
        assert text == f"{digits}/350" and not digits.startswith("0") and len(digits) <= 3


def test_p4_mean_of_valid_scores_is_valid():
    for a in SCORES:
        for b in SCORES:
            assert c3l.is_valid(c3l.aggregate([a, b]))
    # n scores: the mean depends on the sum only, and every sum n..350n is reachable
    for n in range(1, 21):
        for s in range(n, 350 * n + 1):
            assert 1 <= round_div(s, n) <= 350


def test_p5_from_scale_is_valid():
    for m in range(1, 101):
        for s in range(m + 1):
            assert c3l.is_valid(c3l.from_scale(s, m))
    for m in (1000, 99_999, 100_000):
        for s in (0, 1, m // 2, m - 1, m):
            assert c3l.is_valid(c3l.from_scale(s, m))


def test_p6_no_rounded_variant_lands_on_a_half():
    # round (k*w/b): exactly on a half when (2*k*w) mod (2*b) == b
    for w in SCORES:
        for k, b in ((2, 70), (4, 70), (10, 35), (2, 7)):
            assert (2 * k * w) % (2 * b) != b
        for exact in (c3l.to_scale(w, 5) * 4, c3l.to_scale(w, 5) * 2,
                      c3l.to_scale(w, 10) * 10, c3l.to_scale(w, 100)):
            assert (exact - Fraction(1, 2)).denominator != 1


def test_p7_clamp_changes_exactly_scores_1_to_8():
    changed = [w for w in SCORES if units(w) != round_div(4 * w, 70)]
    assert changed == list(range(1, 9))
    for w in SCORES:
        assert 1 <= units(w) <= 20 and round_div(4 * w, 70) <= 20
        assert c3l.quarter_stars(w) == Fraction(units(w), 4)


def test_p8_round_trip_changes_band_for_exactly_32_scores_into_the_band_below():
    changed = [w for w in SCORES if c3l.band(round_trip(w)) != c3l.band(w)]
    assert changed == CHANGE_SET and len(changed) == 32
    for w in SCORES:
        assert c3l.is_valid(round_trip(w))
    for w in changed:
        assert band_no(round_trip(w)) == band_no(w) - 1
    assert round_trip(71) == 70


# ---- the folders ----

@pytest.mark.parametrize("tool", TOOLS)
def test_each_tool_folder_has_a_readme_with_a_command(tool):
    readme = VERIFY / tool / "README.md"
    assert readme.is_file(), readme
    text = readme.read_text(encoding="utf-8")
    assert "```" in text, "README must give the exact command"
    for word in ("general", "exhaustive"):
        assert word in text.lower(), f"{tool} README must say which facts are {word}"


def test_check_script_has_one_function_per_tool():
    script = (ROOT / "scripts" / "check_verify_more.sh").read_text(encoding="utf-8")
    for tool in TOOLS:
        assert re.search(rf"^check_{tool}\(\)", script, flags=re.M), tool


def test_workflow_has_one_job_per_tool_and_only_allowed_actions():
    text = (ROOT / ".github" / "workflows" / "verify-more.yml").read_text(encoding="utf-8")
    for tool in TOOLS:
        assert re.search(rf"^  {tool}:", text, flags=re.M), tool
    uses = set(re.findall(r"uses:\s*(\S+)", text))
    assert uses <= {"actions/checkout@v7.0.1", "actions/setup-python@v7.1.0"}, uses
    assert "contents: read" in text


ESCAPE_HATCHES = [
    r"\bsorry\b",
    r"\badmit\b",
    r"\bpostulate\b",
    r"assume\s+false",
    r"assume\s*\{\s*false\s*\}",
    r"assume\s*\(\s*false\s*\)",
    r"\{-#\s*TERMINATING\s*#-\}",
    r"pragma\s+Assume\b",
    r"__CPROVER_assume\s*\(\s*(0|false)\s*\)",
]
SOURCE_SUFFIXES = {".mlw", ".agda", ".c", ".h", ".rs", ".lp", ".mzn", ".ads", ".adb", ".gpr", ".py", ".toml"}


def test_no_escape_hatches_in_sources():
    files = [p for p in VERIFY.rglob("*") if p.is_file() and p.suffix in SOURCE_SUFFIXES
             and not {"target", "obj", "alire", ".hypothesis", "__pycache__"} & set(p.parts)]
    assert len(files) >= 20
    for path in files:
        text = path.read_text(encoding="utf-8")
        for pattern in ESCAPE_HATCHES:
            assert not re.search(pattern, text, flags=re.I), f"{path}: matches {pattern}"
