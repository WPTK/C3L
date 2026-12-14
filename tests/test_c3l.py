"""Tests for the C3L reference implementation.

Every example on https://wptk.org/350.html is checked here, plus the four
rules the page does not state (no 0, no decimals, the reverse conversion and
its floor of 1, round half up everywhere).
"""

from decimal import Decimal
from fractions import Fraction as F

import pytest

import c3l
from c3l import C3LError


# --- valid scores -----------------------------------------------------------


@pytest.mark.parametrize("score", [1, 2, 70, 175, 267, 349, 350])
def test_valid_scores(score):
    assert c3l.validate(score) == score
    assert c3l.is_valid(score)


@pytest.mark.parametrize(
    "score", [0, 351, -1, 1000, 267.0, 3.5, "267", None, True, F(267), Decimal(267)]
)
def test_invalid_scores(score):
    assert not c3l.is_valid(score)
    with pytest.raises(C3LError):
        c3l.validate(score)


def test_zero_and_351_rejected_everywhere():
    for bad in (0, 351):
        for fn in (
            c3l.validate,
            c3l.band,
            c3l.serialize,
            c3l.half_stars,
            c3l.quarter_stars,
            c3l.ten_point,
            c3l.hundred_point,
        ):
            with pytest.raises(C3LError):
                fn(bad)
        with pytest.raises(C3LError):
            c3l.to_scale(bad, 5)
        with pytest.raises(C3LError):
            c3l.aggregate([267, bad])
        with pytest.raises(C3LError):
            c3l.parse(f"{bad}/350")


# --- bands ------------------------------------------------------------------


@pytest.mark.parametrize(
    "score, name",
    [
        (1, "Poor"),
        (70, "Poor"),
        (71, "Fair"),
        (140, "Fair"),
        (141, "Average"),
        (210, "Average"),
        (211, "Good"),
        (280, "Good"),
        (281, "Excellent"),
        (350, "Excellent"),
        (267, "Good"),
        (78, "Fair"),
        (103, "Fair"),
        (200, "Average"),
        (287, "Excellent"),
    ],
)
def test_band(score, name):
    assert c3l.band(score) == name


def test_band_ranges_match_the_page():
    assert [c3l.band_range(b) for b in c3l.BANDS] == [
        (1, 70),
        (71, 140),
        (141, 210),
        (211, 280),
        (281, 350),
    ]


def test_every_score_is_in_exactly_the_band_whose_range_holds_it():
    for score in range(1, 351):
        low, high = c3l.band_range(c3l.band(score))
        assert low <= score <= high


def test_band_range_rejects_unknown_band():
    with pytest.raises(C3LError):
        c3l.band_range("Meh")


# --- serialization and parsing ---------------------------------------------


def test_serialize():
    assert c3l.serialize(267) == "267/350"
    assert c3l.serialize(1) == "1/350"
    assert c3l.serialize(350) == "350/350"


def test_round_trip_every_score():
    for score in range(1, 351):
        assert c3l.parse(c3l.serialize(score)) == score


@pytest.mark.parametrize(
    "text",
    [
        "0/350",  # 0 is not a score
        "00/350",
        "0267/350",  # leading zeros
        "07/350",
        "007/350",
        "351/350",  # over 350
        "999/350",
        "1000/350",
        "267/5",  # wrong denominator
        "267/100",
        "267/0350",
        "267/350.0",
        "267/35",
        "267/3500",
        "267",  # no denominator
        "267/",
        "/350",
        "",
        "267/350/350",
        " 267/350",  # no whitespace anywhere
        "267/350 ",
        "267/350\n",
        "267 / 350",
        "+267/350",
        "-267/350",
        "267.0/350",
        "267.5/350",
        "2e2/350",
        "٢٦٧/350",  # Arabic-Indic digits
        "２６７/350",  # fullwidth digits
        "267⁄350",  # fraction slash
        "CCLXVII/CCCL",
    ],
)
def test_parse_rejects(text):
    with pytest.raises(C3LError):
        c3l.parse(text)


def test_parse_rejects_non_strings():
    for bad in (267, None, b"267/350"):
        with pytest.raises(C3LError):
            c3l.parse(bad)


# --- rounding ---------------------------------------------------------------


def test_round_half_up_is_not_bankers_rounding():
    assert c3l.round_half_up(F(1, 2)) == 1  # round(0.5) == 0 in Python
    assert c3l.round_half_up(F(5, 2)) == 3  # round(2.5) == 2 in Python
    assert c3l.round_half_up(F(525, 2)) == 263  # round(262.5) == 262 in Python
    assert c3l.round_half_up(2.5) == 3
    assert c3l.round_half_up("2.5") == 3
    assert c3l.round_half_up(Decimal("2.5")) == 3
    assert c3l.round_half_up(F(249, 100)) == 2
    assert c3l.round_half_up(7) == 7


def test_to_fixed():
    assert c3l.to_fixed(F(267, 70), 2) == "3.81"
    assert c3l.to_fixed(F(267, 70), 4) == "3.8143"
    assert c3l.to_fixed(F(1, 8), 2) == "0.13"  # exact half goes up
    assert c3l.to_fixed(F(1, 200), 2) == "0.01"
    assert c3l.to_fixed(4, 1) == "4.0"
    assert c3l.to_fixed(F(5, 2), 0) == "3"


# --- aggregation ------------------------------------------------------------


@pytest.mark.parametrize(
    "scores, expected",
    [
        ([267], 267),
        ([267, 300, 141], 236),
        ([267, 280], 274),  # 273.5 goes up
        ([1, 2], 2),  # 1.5 goes up
        ([70, 71], 71),  # 70.5 goes up, and crosses a band boundary
        ([262, 263], 263),  # 262.5 goes up; round() would give 262
        ([349, 350], 350),
        ([1, 2, 2, 2], 2),  # 1.75
        ([1, 1, 1, 2], 1),  # 1.25
        ([100, 101, 101], 101),  # 100.67
        ([100, 100, 101], 100),  # 100.33
        ([1, 350], 176),  # 175.5 goes up
    ],
)
def test_aggregate(scores, expected):
    assert c3l.aggregate(scores) == expected


def test_every_adjacent_pair_rounds_up():
    for low in range(1, 350):
        assert c3l.aggregate([low, low + 1]) == low + 1


def test_aggregate_is_always_a_valid_score():
    assert c3l.is_valid(c3l.aggregate(range(1, 351)))
    assert c3l.is_valid(c3l.aggregate(iter([1, 1, 1])))


def test_aggregate_rejects_empty_and_invalid():
    with pytest.raises(C3LError):
        c3l.aggregate([])
    with pytest.raises(C3LError):
        c3l.aggregate([267, 267.5])


# --- conversion to reference scales (the page's table for W = 267) -----------


@pytest.mark.parametrize(
    "maximum, shown",
    [
        (5, "3.81"),  # 5-star
        (10, "7.63"),  # 10-point
        (100, "76.29"),  # 100-point and percentage
        (4, "3.05"),  # 4.0 scale
        (3, "2.29"),  # 3-star
    ],
)
def test_page_table_for_267(maximum, shown):
    assert c3l.to_fixed(c3l.to_scale(267, maximum), 2) == shown


def test_page_formulas():
    for w in range(1, 351):
        assert c3l.to_scale(w, 1) == F(w, 350)  # normalize
        assert c3l.to_scale(w, 5) == F(w, 70)
        assert c3l.to_scale(w, 10) == F(w, 35)
        assert c3l.to_scale(w, 100) == w / F("3.5")
        assert c3l.to_scale(w, 4) == w / F("87.5")
        assert c3l.to_scale(w, 3) == F(3 * w, 350)


def test_page_worked_example_267():
    raw = c3l.to_scale(267, 5)
    assert c3l.to_fixed(raw, 4) == "3.8143"
    assert c3l.to_fixed(raw * 2, 4) == "7.6286"
    assert c3l.round_half_up(raw * 2) == 8
    assert c3l.half_stars(267) == 4
    # The page prints 15.2572 here; the exact value is 15.25714..., so 15.2571.
    assert c3l.to_fixed(raw * 4, 4) == "15.2571"
    assert c3l.round_half_up(raw * 4) == 15
    assert c3l.quarter_stars(267) == F("3.75")


def test_to_scale_extremes():
    assert c3l.to_scale(350, 5) == 5
    assert c3l.to_scale(1, 5) == F(1, 70)
    assert c3l.to_scale(350, "4.0") == 4


@pytest.mark.parametrize("maximum", [0, -5, "abc", None, float("nan"), float("inf")])
def test_bad_maximum(maximum):
    with pytest.raises(C3LError):
        c3l.to_scale(267, maximum)
    with pytest.raises(C3LError):
        c3l.from_scale(1, maximum)


# --- conversion from reference scales ---------------------------------------


@pytest.mark.parametrize(
    "value, maximum, expected",
    [
        (7.5, 10, 263),  # 262.5 goes up
        ("7.5", 10, 263),
        (Decimal("7.5"), 10, 263),
        (F(15, 2), 10, 263),
        (3.75, 5, 263),  # 262.5 again
        (4, 5, 280),
        (5, 5, 350),
        (10, 10, 350),
        (100, 100, 350),
        (4, 4, 350),
        (3, 3, 350),
        (7.6, 10, 266),
        (76, 100, 266),
        (3, 4, 263),  # 262.5 goes up
        (2, 3, 233),  # 233.33
        (1, 3, 117),  # 116.67
        (0.5, 5, 35),
        (0.25, 5, 18),  # 17.5 goes up
        (1, 100, 4),  # 3.5 goes up
        (0, 5, 1),  # floor of 1
        (0, 100, 1),
        (0.001, 5, 1),  # 0.07 rounds to 0, floor of 1
        (0.1, 100, 1),  # 0.35 rounds to 0, floor of 1
        (1, 350, 1),
    ],
)
def test_from_scale(value, maximum, expected):
    assert c3l.from_scale(value, maximum) == expected


def test_page_reverse_formulas_agree_on_whole_results():
    # W = 70 * stars, W = 35 * score10, W = 3.5 * score100, W = 87.5 * GPA
    assert c3l.from_scale(3, 5) == 70 * 3
    assert c3l.from_scale(8, 10) == 35 * 8
    assert c3l.from_scale(80, 100) == 280
    assert c3l.from_scale(2, 4) == 175


def test_from_scale_is_always_a_valid_score():
    for step in range(0, 501):
        assert c3l.is_valid(c3l.from_scale(F(step, 100), 5))


@pytest.mark.parametrize("value, maximum", [(-1, 5), (5.01, 5), (11, 10), ("x", 5)])
def test_from_scale_rejects_out_of_range(value, maximum):
    with pytest.raises(C3LError):
        c3l.from_scale(value, maximum)


def test_identity_round_trip():
    for w in range(1, 351):
        assert c3l.from_scale(w, 350) == w
        assert c3l.from_scale(c3l.to_scale(w, 5), 5) == w


# --- rounded variants --------------------------------------------------------


def test_variants_for_267():
    assert c3l.half_stars(267) == 4
    assert c3l.quarter_stars(267) == F("3.75")
    assert c3l.ten_point(267) == F("7.6")
    assert c3l.hundred_point(267) == 76


@pytest.mark.parametrize("score", range(1, 9))
def test_quarter_star_clamp_scores_1_to_8(score):
    unclamped = F(c3l.round_half_up(c3l.to_scale(score, 5) * 4), 4)
    assert unclamped == 0
    assert c3l.quarter_stars(score) == F(1, 4)


def test_quarter_star_clamp_affects_only_1_to_8():
    for score in range(9, 351):
        unclamped = F(c3l.round_half_up(c3l.to_scale(score, 5) * 4), 4)
        assert F(1, 4) <= unclamped <= 5
        assert c3l.quarter_stars(score) == unclamped
    assert c3l.quarter_stars(9) == F(1, 4)  # 0.25 by rounding, not by the clamp
    assert c3l.quarter_stars(350) == 5


def test_variant_ranges_and_steps():
    for score in range(1, 351):
        half = c3l.half_stars(score)
        assert 0 <= half <= 5 and (half * 2).denominator == 1
        quarter = c3l.quarter_stars(score)
        assert F(1, 4) <= quarter <= 5 and (quarter * 4).denominator == 1
        ten = c3l.ten_point(score)
        assert 0 <= ten <= 10 and (ten * 10).denominator == 1
        hundred = c3l.hundred_point(score)
        assert isinstance(hundred, int) and 0 <= hundred <= 100


def test_variant_edges():
    assert c3l.half_stars(17) == 0  # 0.4857 doubled rounds down
    assert c3l.half_stars(18) == F(1, 2)
    assert c3l.half_stars(350) == 5
    assert c3l.ten_point(1) == 0
    assert c3l.ten_point(2) == F(1, 10)
    assert c3l.ten_point(350) == 10
    assert c3l.hundred_point(1) == 0
    assert c3l.hundred_point(2) == 1
    assert c3l.hundred_point(350) == 100
    assert c3l.hundred_point(287) == 82  # the page's "82/100"


def test_no_variant_ever_lands_on_a_tie():
    # The spec notes this: for integer scores the variants never hit an exact
    # half, so the tie rule only matters for aggregation and from_scale.
    for score in range(1, 351):
        raw = c3l.to_scale(score, 5)
        for scaled in (raw * 2, raw * 4, c3l.to_scale(score, 10) * 10,
                       c3l.to_scale(score, 100)):
            assert (scaled * 2).denominator != 1 or scaled.denominator == 1


# --- quarter-star round trip and bands ---------------------------------------


def test_quarter_star_round_trip_lowers_the_band_for_exactly_32_scores():
    changed = [w for w in range(1, 351) if c3l.band(c3l.from_scale(c3l.quarter_stars(w), 5)) != c3l.band(w)]
    assert changed == [*range(71, 79), *range(141, 149), *range(211, 219), *range(281, 289)]
    for w in changed:
        back = c3l.from_scale(c3l.quarter_stars(w), 5)
        assert c3l.BANDS.index(c3l.band(back)) == c3l.BANDS.index(c3l.band(w)) - 1
    assert c3l.from_scale(c3l.quarter_stars(71), 5) == 70
