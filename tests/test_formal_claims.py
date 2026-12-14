"""Brute-force every claim made in alloy/c3l.als and lean/C3L.lean.

The formal models state their claims over the 350 valid scores. This file
checks the same claims against the reference implementation, with plain
Python integer and Fraction arithmetic, so a mistake in a model or in the
implementation shows up here without Alloy or Lean installed.
"""

import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
SCORES = range(1, 351)


def round_div(a, b):
    """Round half up of a / b in natural numbers."""
    return (2 * a + b) // (2 * b)


def q_raw(w):
    return round_div(4 * w, 70)


def q_of(w):
    return min(20, max(1, q_raw(w)))


def back(q):
    return max(1, round_div(350 * q, 20))


def rt(w):
    return back(q_of(w))


def round_trip(w):
    """The round trip through the reference implementation."""
    return c3l.from_scale(c3l.quarter_stars(w), 5)


CHANGED = [w for start in (71, 141, 211, 281) for w in range(start, start + 8)]


def test_bands_exactly_one():
    for w in SCORES:
        names = [n for n in c3l.BANDS if c3l.band_range(n)[0] <= w <= c3l.band_range(n)[1]]
        assert len(names) == 1
        assert c3l.band(w) == names[0]
        assert c3l.BANDS.index(names[0]) + 1 == math.ceil(w / 70)


def test_band_boundaries():
    assert [c3l.band(w) for w in (70, 71, 140, 141, 210, 211, 280, 281)] == [
        "Poor", "Fair", "Fair", "Average", "Average", "Good", "Good", "Excellent",
    ]


def test_invalid_scores():
    assert not c3l.is_valid(0)
    assert not c3l.is_valid(351)


def test_parse_serialize():
    for w in SCORES:
        assert c3l.parse(c3l.serialize(w)) == w


def test_aggregate_of_two_is_valid():
    for a in SCORES:
        for b in SCORES:
            assert c3l.is_valid(c3l.aggregate([a, b]))
            assert c3l.aggregate([a, b]) == round_div(a + b, 2)


@pytest.mark.parametrize(
    "scores",
    [[1], [350], [1, 1, 350], [1, 350, 350], [1] * 7 + [350] * 5, [175] * 9, [1, 2], [349, 350]],
)
def test_aggregate_of_list_is_valid(scores):
    assert c3l.is_valid(c3l.aggregate(scores))


def test_from_scale_is_valid():
    for m in range(1, 101):
        for s in range(0, m + 1):
            w = c3l.from_scale(s, m)
            assert c3l.is_valid(w)
            assert w == max(1, round_div(350 * s, m))


def test_no_rounded_variant_lands_on_a_half():
    for w in SCORES:
        for exact in (
            c3l.to_scale(w, 5) * 4,
            c3l.to_scale(w, 5) * 2,
            c3l.to_scale(w, 10) * 10,
            c3l.to_scale(w, 100),
        ):
            assert (exact - Fraction(1, 2)).denominator != 1


def test_quarter_star_formula_and_clamp():
    clamped = [w for w in SCORES if q_of(w) != q_raw(w)]
    assert clamped == list(range(1, 9))
    for w in SCORES:
        assert 1 <= q_of(w) <= 20
        assert c3l.quarter_stars(w) == Fraction(q_of(w), 4)
        assert round_div(4 * w, 70) <= 20


def test_round_trip_formula_matches_implementation():
    for w in SCORES:
        assert rt(w) == round_trip(w)
        assert c3l.is_valid(rt(w))


def test_naive_round_trip_is_false():
    assert c3l.band(71) == "Fair"
    assert round_trip(71) == 70
    assert c3l.band(round_trip(71)) == "Poor"


def test_exactly_32_scores_change_band_each_into_the_band_below():
    changed = [w for w in SCORES if c3l.band(round_trip(w)) != c3l.band(w)]
    assert changed == CHANGED
    assert len(changed) == 32
    for w in changed:
        assert math.ceil(round_trip(w) / 70) == math.ceil(w / 70) - 1


def test_round_trip_band_within_one():
    for w in SCORES:
        assert abs(math.ceil(round_trip(w) / 70) - math.ceil(w / 70)) <= 1


def test_round_trip_distance_bounds():
    distances = {w: abs(round_trip(w) - w) for w in SCORES}
    assert max(distances.values()) == 17
    assert [w for w, d in distances.items() if d == 17] == [1]
    assert all(distances[w] <= 9 for w in range(9, 351))


def test_round_trip_keeps_quarter_units():
    for w in SCORES:
        assert q_of(rt(w)) == q_of(w)


def alloy_q_raw(w):
    """The small form of q_raw used in alloy/c3l.als."""
    r = w % 35
    return 2 * (w // 35) + (2 if r >= 27 else (1 if r >= 9 else 0))


def alloy_back(q):
    """The small form of back used in alloy/c3l.als."""
    return 17 * q + (q + 1) // 2


def test_alloy_small_forms_equal_the_specified_formulas():
    for w in SCORES:
        assert alloy_q_raw(w) == q_raw(w)
    for q in range(1, 21):
        assert alloy_back(q) == back(q)


def test_alloy_intermediate_values_fit_10_bit_ints():
    values = [w + 69 for w in SCORES]
    values += [2 * (w // 35) for w in SCORES]
    values += [17 * q for q in range(1, 21)] + [q + 1 for q in range(1, 21)]
    values += [w - 1 for w in SCORES] + [b * 70 for b in range(1, 6)]
    assert max(values) <= 511


def _code_without_comments(path):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    return re.sub(r"--[^\n]*", "", text)


def test_lean_files_have_no_unfinished_proofs_or_axioms():
    files = list((ROOT / "lean").glob("**/*.lean"))
    files = [f for f in files if ".lake" not in f.parts]
    assert files
    for path in files:
        code = _code_without_comments(path)
        assert not re.search(r"\b(sorry|axiom)\b", code), path
