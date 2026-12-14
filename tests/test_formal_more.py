"""Brute-force every claim made in formal/ (TLA+, Rocq, Isabelle, Dafny, SMT-LIB).

The five folders state the same facts as the earlier Lean and Alloy work. This
file checks those facts against the reference implementation with plain Python,
so a mistake in a model or in the implementation shows up without any of the
formal tools installed. It also fails when a proof source contains an escape
hatch (sorry, Admitted, admit, Axiom, oops, a Dafny assume).
"""

import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
FORMAL = ROOT / "formal"
SCORES = range(1, 351)
CHANGED = [w for start in (71, 141, 211, 281) for w in range(start, start + 8)]


def round_div(a, b):
    """Round half up of a / b, as (2a + b) div (2b)."""
    return (2 * a + b) // (2 * b)


def band_no(w):
    return (w + 69) // 70


def q_raw(w):
    return round_div(4 * w, 70)


def q_of(w):
    return min(20, max(1, q_raw(w)))


def back(q):
    return max(1, round_div(350 * q, 20))


def rt(w):
    return back(q_of(w))


def digits(w):
    """The digit model used by every formal folder: most significant first."""
    if w < 10:
        return [w]
    if w < 100:
        return [w // 10, w % 10]
    return [w // 100, (w // 10) % 10, w % 10]


def parse_digits(ds):
    if not (1 <= len(ds) <= 3 and all(0 <= d <= 9 for d in ds) and ds[0] != 0):
        return None
    value = 0
    for d in ds:
        value = value * 10 + d
    return value if 1 <= value <= 350 else None


# ---- the facts, against c3l ----


def test_bands_exactly_one_and_boundaries():
    for w in SCORES:
        holding = [b for b in range(1, 6) if (b - 1) * 70 < w <= b * 70]
        assert holding == [band_no(w)]
        assert c3l.BANDS[band_no(w) - 1] == c3l.band(w)
    assert [band_no(w) for w in (70, 71, 140, 141, 210, 211, 280, 281)] == [1, 2, 2, 3, 3, 4, 4, 5]
    assert not c3l.is_valid(0) and not c3l.is_valid(351)


def test_parse_serialize_digit_model():
    for w in SCORES:
        assert parse_digits(digits(w)) == w
        assert "".join(map(str, digits(w))) + "/350" == c3l.serialize(w)
        assert c3l.parse(c3l.serialize(w)) == w
    for bad in ([0, 5], [0, 5, 5], [3, 5, 1], [1, 0, 0, 0], [0], []):
        assert parse_digits(bad) is None


def test_mean_of_valid_scores_is_valid_for_every_sum():
    for n in range(1, 31):
        for s in range(n, 350 * n + 1):
            assert 1 <= round_div(s, n) <= 350
    for a in SCORES:
        for b in SCORES:
            assert c3l.aggregate([a, b]) == round_div(a + b, 2) == (a + b + 1) // 2
    assert round_div(1 + 350, 2) == 176
    assert c3l.aggregate([350, 350, 350]) == 350


def test_from_scale_always_valid():
    for m in range(1, 101):
        for s in range(0, m + 1):
            w = max(1, round_div(350 * s, m))
            assert 1 <= w <= 350
            assert w == c3l.from_scale(s, m)
    assert round_div(0, 5) == 0  # the floor of 1 matters


def test_no_rounded_variant_on_a_half():
    for w in SCORES:
        for a, b in ((4 * w, 70), (2 * w, 70), (10 * w, 35), (2 * w, 7)):
            assert (2 * a) % (2 * b) != b
        for exact in (c3l.to_scale(w, 5) * 4, c3l.to_scale(w, 5) * 2,
                      c3l.to_scale(w, 10) * 10, c3l.to_scale(w, 100)):
            assert (exact - Fraction(1, 2)).denominator != 1


def test_quarter_clamp_exactly_1_to_8():
    assert [w for w in SCORES if q_of(w) != q_raw(w)] == list(range(1, 9))
    assert [w for w in SCORES if q_raw(w) == 0] == list(range(1, 9))
    assert max(q_raw(w) for w in SCORES) <= 20
    for w in SCORES:
        assert 1 <= q_of(w) <= 20
        assert c3l.quarter_stars(w) == Fraction(q_of(w), 4)


def test_round_trip_facts():
    for w in SCORES:
        assert rt(w) == c3l.from_scale(c3l.quarter_stars(w), 5)
        assert 1 <= rt(w) <= 350
        assert q_of(rt(w)) == q_of(w)
        assert abs(band_no(rt(w)) - band_no(w)) <= 1
        if band_no(rt(w)) != band_no(w):
            assert band_no(rt(w)) == band_no(w) - 1
    changed = [w for w in SCORES if band_no(rt(w)) != band_no(w)]
    assert changed == CHANGED and len(changed) == 32
    assert rt(71) == 70 and band_no(71) == 2 and band_no(70) == 1
    assert [w for w in SCORES if c3l.band(rt(w)) != c3l.band(w)] == CHANGED
    for w in SCORES:
        assert math.ceil(rt(w) / 70) == band_no(rt(w))


# ---- the constants the folders quote ----


def test_smt_formulas_match_python():
    # The SMT-LIB scripts use these closed forms.
    for w in SCORES:
        assert q_raw(w) == (8 * w + 70) // 140
    for q in range(1, 21):
        assert back(q) == max(1, (700 * q + 20) // 40)


# ---- no escape hatches in the sources ----


def strip_isabelle(text):
    # (* ... *) comments nest in Isabelle; \<open>...\<close> text blocks are kept as code.
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r"\(\*(?:(?!\(\*|\*\)).)*\*\)", "", text, flags=re.S)
    return text


def strip_rocq(text):
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r"\(\*(?:(?!\(\*|\*\)).)*\*\)", "", text, flags=re.S)
    return text


def strip_line_comments(text, marker):
    return re.sub(re.escape(marker) + r"[^\n]*", "", text)


def sources(pattern):
    files = sorted(FORMAL.glob(pattern))
    assert files, pattern
    return files


@pytest.mark.parametrize("path", sources("rocq/*.v"), ids=lambda p: p.name)
def test_rocq_has_no_escape_hatches(path):
    code = strip_rocq(path.read_text(encoding="utf-8"))
    assert not re.search(r"\b(Admitted|admit|Axiom|Axioms|Parameter|Hypothesis|Conjecture|Abort)\b", code)


@pytest.mark.parametrize("path", sources("isabelle/*.thy"), ids=lambda p: p.name)
def test_isabelle_has_no_escape_hatches(path):
    code = strip_isabelle(path.read_text(encoding="utf-8"))
    assert not re.search(r"\b(sorry|oops|axiomatization|axioms|skip_proofs|quick_and_dirty)\b", code)


@pytest.mark.parametrize("path", sources("dafny/*.dfy"), ids=lambda p: p.name)
def test_dafny_has_no_assume(path):
    code = strip_line_comments(path.read_text(encoding="utf-8"), "//")
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    assert not re.search(r"\bassume\b|\{:axiom\}|\{:verify\s+false\}|\bextern\b", code)


@pytest.mark.parametrize("path", sources("tla/*.tla"), ids=lambda p: p.name)
def test_tla_has_no_unchecked_assumes(path):
    code = strip_line_comments(path.read_text(encoding="utf-8"), "\\*")
    assert "ASSUME" in code
    assert not re.search(r"ASSUME\s+TRUE", code)


def test_smt_scripts_expect_comments_match_check_sat():
    for path in sources("smt/*.smt2"):
        text = path.read_text(encoding="utf-8")
        expects = re.findall(r"^; expect: (sat|unsat)$", text, flags=re.M)
        checks = re.findall(r"^\(check-sat\)$", text, flags=re.M)
        assert len(expects) == len(checks) > 0, path
        assert "assert false" not in text
