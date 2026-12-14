"""Exhaustive enumeration: every score 1..350, every adjacent pair, every pair of scores."""

import itertools

import c3l_facts as f
import pytest

try:
    import c3l  # the reference implementation, when src/ is on the path
except ImportError:  # pragma: no cover
    c3l = None

SCORES = f.SCORES


def test_every_score_in_exactly_one_band():
    assert all(f.fact_one_band(w) for w in SCORES)


def test_band_boundaries_and_invalid_scores():
    assert f.fact_boundaries()


def test_parse_serialize_all_scores():
    assert all(f.fact_parse_serialize(w) for w in SCORES)


def test_mean_of_every_pair_is_valid():
    assert all(f.fact_mean_valid((a, b)) for a, b in itertools.product(SCORES, SCORES))


def test_from_scale_valid_for_every_small_maximum():
    assert all(f.fact_from_scale_valid(s, m) for m in range(1, 201) for s in range(m + 1))


def test_no_rounded_variant_lands_on_a_half():
    assert all(f.fact_no_half(w) for w in SCORES)


def test_quarter_star_clamp_changes_exactly_scores_1_to_8():
    assert all(f.fact_clamp(w) for w in SCORES)
    assert [w for w in SCORES if f.q(w) != f.q_raw(w)] == list(range(1, 9))


def test_round_trip_is_valid_and_changes_band_for_exactly_32_scores():
    assert all(f.fact_round_trip_valid(w) for w in SCORES)
    assert all(f.fact_band_change(w) for w in SCORES)
    changed = [w for w in SCORES if f.band(f.round_trip(w)) != f.band(w)]
    assert changed == list(f.CHANGE_SET)
    assert len(changed) == 32


def test_adjacent_pairs_band_steps_by_zero_or_one():
    for w in range(1, 350):
        step = f.band(w + 1) - f.band(w)
        assert step in (0, 1)
        assert (step == 1) == (w % 70 == 0)


def test_adjacent_pairs_quarter_units_and_round_trip_never_decrease():
    for w in range(1, 350):
        assert f.q(w + 1) - f.q(w) in (0, 1)
        assert f.round_trip(w + 1) >= f.round_trip(w)
        assert f.band(f.round_trip(w + 1)) >= f.band(f.round_trip(w))


@pytest.mark.skipif(c3l is None, reason="reference implementation not importable")
def test_model_agrees_with_reference_implementation():
    for w in SCORES:
        assert c3l.BANDS.index(c3l.band(w)) + 1 == f.band(w)
        assert c3l.parse(c3l.serialize(w)) == f.parse(f.serialize(w)) == w
        assert c3l.from_scale(c3l.quarter_stars(w), 5) == f.round_trip(w)
        assert c3l.quarter_stars(w) * 4 == f.q(w)
        assert c3l.hundred_point(w) == f.rdiv(2 * w, 7)
