"""Property-based tests with Hypothesis over the same facts."""

import c3l_facts as f
from hypothesis import given, settings
from hypothesis import strategies as st

score = st.integers(min_value=1, max_value=350)


@given(score)
def test_one_band(w):
    assert f.fact_one_band(w)


@given(score)
def test_parse_serialize(w):
    assert f.fact_parse_serialize(w)


@given(st.lists(score, min_size=1, max_size=200))
def test_mean_of_valid_scores_is_valid(scores):
    assert f.fact_mean_valid(scores)


@given(
    st.integers(min_value=1, max_value=10**9).flatmap(
        lambda m: st.tuples(st.integers(min_value=0, max_value=m), st.just(m))
    )
)
def test_from_scale_is_valid_for_any_maximum(sm):
    s, m = sm
    assert f.fact_from_scale_valid(s, m)


@given(score)
def test_no_rounded_variant_on_a_half(w):
    assert f.fact_no_half(w)


@given(score)
def test_clamp(w):
    assert f.fact_clamp(w)


@given(score)
def test_round_trip(w):
    assert f.fact_round_trip_valid(w)
    assert f.fact_band_change(w)


@given(st.text(max_size=12))
def test_parse_only_accepts_canonical_forms(text):
    value = f.parse(text)
    if value is not None:
        assert f.is_valid(value)
        assert f.serialize(value) == text


@settings(max_examples=200)
@given(score, score)
def test_mean_of_two_is_between_the_two(a, b):
    assert min(a, b) <= f.mean((a, b)) <= max(a, b)
