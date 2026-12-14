"""Step definitions for the C3L conformance features.

Every step runs the scenario against the reference implementation, `c3l`.
"""

import ast
import codecs
import re
from fractions import Fraction

from behave import given, then, use_step_matcher, when  # noqa: F401

use_step_matcher("re")


def _c3l():
    import c3l

    return c3l


def _literal(text):
    return ast.literal_eval(text.strip())


def _fails(function, *args):
    c3l = _c3l()
    try:
        function(*args)
    except c3l.C3LError:
        return True
    return False


# --- scores and bands ---------------------------------------------------------------------


@when(r"I check whether (?P<value>.+) is a score")
def check_is_score(context, value):
    context.answer = _c3l().is_valid(_literal(value))


@then(r"the answer is (?P<answer>yes|no)")
def answer_is(context, answer):
    assert context.answer == (answer == "yes")


@when(r"I find the band of the (?:score|value) (?P<value>.+)")
def find_band(context, value):
    c3l = _c3l()
    context.band, context.band_failed = None, False
    try:
        context.band = c3l.band(_literal(value))
    except c3l.C3LError:
        context.band_failed = True


@then(r'the band is "(?P<band>[A-Za-z]+)"')
def band_is(context, band):
    assert context.band == band


@then(r"finding the band fails")
def finding_band_fails(context):
    assert context.band_failed


@then(r'the band "(?P<band>[A-Za-z]+)" runs from (?P<lowest>\d+) to (?P<highest>\d+)')
def band_runs(context, band, lowest, highest):
    assert _c3l().band_range(band) == (int(lowest), int(highest))


@then(r"every score from 1 to 350 is in exactly one band")
def every_score_one_band(context):
    c3l = _c3l()
    for score in range(1, 351):
        containing = [
            name
            for name in c3l.BANDS
            if c3l.band_range(name)[0] <= score <= c3l.band_range(name)[1]
        ]
        assert containing == [c3l.band(score)], score


@then(r"each band holds 70 scores")
def each_band_70(context):
    c3l = _c3l()
    for name in c3l.BANDS:
        low, high = c3l.band_range(name)
        assert high - low + 1 == 70, name


# --- serialization and parsing ---------------------------------------------------------------


@when(r"I serialize the score (?P<score>\d+)")
def serialize(context, score):
    context.serialized = _c3l().serialize(int(score))


@then(r'the text is "(?P<text>.+)"')
def text_is(context, text):
    assert context.serialized == text


def _parse(text):
    c3l = _c3l()
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return None


@when(r'I parse the text "(?P<text>.*)"')
def parse_text(context, text):
    context.parsed = _parse(text)


@then(r"the parsed score is (?P<score>\d+)")
def parsed_score_is(context, score):
    assert context.parsed == int(score)


@then(r"parsing fails")
def parsing_fails(context):
    assert context.parsed is None


@then(r'parsing "(?P<text>.*)" fails')
def parsing_text_fails(context, text):
    assert _parse(codecs.decode(text, "unicode_escape")) is None


@then(r"parsing the serialization of every score from 1 to 350 gives back that score")
def round_trip_serialization(context):
    c3l = _c3l()
    for score in range(1, 351):
        assert c3l.parse(c3l.serialize(score)) == score


@then(r'exactly 350 strings of the form "n/350" can be parsed')
def exactly_350_strings(context):
    accepted = [n for n in range(0, 10000) if _parse(f"{n}/350") is not None]
    assert accepted == list(range(1, 351))


def _abnf_regex(abnf):
    """Translate the grammar in grammar/c3l.abnf into regular expressions, one per rule."""
    text = re.sub(r";[^\n]*", "", abnf)
    rules = {}
    for line in text.splitlines():
        if "=" in line:
            name, body = line.split("=", 1)
            rules[name.strip()] = body.strip()
    rules["DIGIT"] = "%x30-39"

    def char(code):
        return re.escape(chr(int(code, 16)))

    def build(name):
        alternatives = []
        for alternative in rules[name].split(" / "):
            parts = []
            for item in alternative.split():
                if item.startswith('"'):
                    parts.append(re.escape(item.strip('"')))
                elif item.startswith("%x") and "-" in item:
                    low, high = item[2:].split("-")
                    parts.append(f"[{char(low)}-{char(high)}]")
                elif item.startswith("%x"):
                    parts.append("".join(char(code) for code in item[2:].split(".")))
                else:
                    parts.append(f"(?:{build(item)})")
            alternatives.append("".join(parts))
        return "|".join(alternatives)

    return re.compile(build("c3l-string"))


@then(
    r'the grammar in grammar/c3l\.abnf matches exactly the 350 strings from "1/350" to '
    r'"350/350"'
)
def grammar_matches(context):
    abnf = (context.root / "grammar" / "c3l.abnf").read_text(encoding="utf-8")
    pattern = _abnf_regex(abnf)
    candidates = [f"{n}/350" for n in range(0, 10000)]
    candidates += ["267", "/350", "267/", "267/5", "267/0350", "267/350.0", "267 / 350", ""]
    candidates += ["267/350/350", "0267/350", "+1/350", "1e2/350", "\u0663/350"]
    for text in candidates:
        assert (pattern.fullmatch(text) is not None) == (_parse(text) is not None), text
    assert sum(1 for text in candidates if pattern.fullmatch(text)) == 350


# --- aggregation -------------------------------------------------------------------------------


def _scores(text):
    return [_literal(item) for item in text.split(",")]


@when(r"I aggregate the scores (?P<scores>.+)")
def aggregate_scores(context, scores):
    c3l = _c3l()
    context.scores = _scores(scores)
    context.aggregate, context.aggregate_failed = None, False
    try:
        context.aggregate = c3l.aggregate(context.scores)
    except c3l.C3LError:
        context.aggregate_failed = True


@when(r"I aggregate no scores")
def aggregate_none(context):
    c3l = _c3l()
    context.aggregate, context.aggregate_failed = None, False
    try:
        context.aggregate = c3l.aggregate([])
    except c3l.C3LError:
        context.aggregate_failed = True


@then(r"the aggregate is (?P<result>\d+)")
def aggregate_is(context, result):
    assert context.aggregate == int(result)


@then(r"the aggregation fails")
def aggregation_fails(context):
    assert context.aggregate_failed


@then(r'the band of the aggregate is "(?P<band>[A-Za-z]+)"')
def band_of_aggregate(context, band):
    assert _c3l().band(context.aggregate) == band


@when(r"I aggregate 1 and 2, and then aggregate that with 3")
def aggregate_of_aggregates(context):
    c3l = _c3l()
    context.aggregate = c3l.aggregate([c3l.aggregate([1, 2]), 3])


@then(r"the result differs from the aggregate of 1, 2, 3")
def differs(context):
    assert context.aggregate != _c3l().aggregate([1, 2, 3])


# --- conversion ----------------------------------------------------------------------------------


@when(r"I convert (?P<value>\S+) on a scale with maximum (?P<max>\S+) to a score")
def convert_from(context, value, max):
    c3l = _c3l()
    context.score, context.conversion_failed = None, False
    try:
        context.score = c3l.from_scale(value, max)
    except c3l.C3LError:
        context.conversion_failed = True


@then(r"the score is (?P<score>\d+)")
def score_is(context, score):
    assert context.score == int(score)


@then(r"the conversion fails")
def conversion_fails(context):
    assert context.conversion_failed


@when(r"I convert the score (?P<score>\d+) to a scale with maximum (?P<max>\S+)")
def convert_to(context, score, max):
    c3l = _c3l()
    context.shown, context.conversion_failed = None, False
    try:
        context.shown = c3l.to_fixed(c3l.to_scale(int(score), max), 2)
    except c3l.C3LError:
        context.conversion_failed = True


@then(r"the value shown with two decimals is (?P<shown>\S+)")
def shown_is(context, shown):
    assert context.shown == shown


@then(r"rounding (?P<number>\S+) gives (?P<result>\d+)")
def rounding(context, number, result):
    assert _c3l().round_half_up(number) == int(result)


# --- rounded variants ----------------------------------------------------------------------------


@when(r"I display the score (?P<score>\d+)")
def display(context, score):
    c3l = _c3l()
    score = int(score)
    context.half = c3l.to_fixed(c3l.half_stars(score), 1)
    context.quarter = c3l.to_fixed(c3l.quarter_stars(score), 2)
    context.ten = c3l.to_fixed(c3l.ten_point(score), 1)
    context.hundred = str(c3l.hundred_point(score))


@then(r"the half-star value is (?P<value>\S+)")
def half_is(context, value):
    assert context.half == value


@then(r"the quarter-star value is (?P<value>\S+)")
def quarter_is(context, value):
    assert context.quarter == value


@then(r"the one-decimal 10-point value is (?P<value>\S+)")
def ten_is(context, value):
    assert context.ten == value


@then(r"the integer 100-point value is (?P<value>\S+)")
def hundred_is(context, value):
    assert context.hundred == value


@then(r"the quarter-star value of the score (?P<score>\d+) is (?P<value>\S+)")
def quarter_of(context, score, value):
    c3l = _c3l()
    assert c3l.to_fixed(c3l.quarter_stars(int(score)), 2) == value


@then(r"the quarter-star clamp changes the result for the scores 1 to 8 and no others")
def clamp_scores(context):
    c3l = _c3l()
    changed = [
        w
        for w in range(1, 351)
        if Fraction(c3l.round_half_up(c3l.to_scale(w, 5) * 4), 4) != c3l.quarter_stars(w)
    ]
    assert changed == list(range(1, 9))


@then(r"every quarter-star value is from 0\.25 to 5\.00 in steps of 0\.25")
def quarter_range(context):
    c3l = _c3l()
    for w in range(1, 351):
        q = c3l.quarter_stars(w)
        assert Fraction(1, 4) <= q <= 5 and (q * 4).denominator == 1, w


@then(r"the half-star value is 0 for the scores 1 to 17 and for no others")
def half_zero(context):
    c3l = _c3l()
    assert [w for w in range(1, 351) if c3l.half_stars(w) == 0] == list(range(1, 18))


_DISPLAYS = {
    "half-star": (lambda c3l, w: c3l.half_stars(w), 5),
    "quarter-star": (lambda c3l, w: c3l.quarter_stars(w), 5),
    "100-point": (lambda c3l, w: c3l.hundred_point(w), 100),
}


@when(
    r"I convert the (?P<display>half-star|quarter-star|100-point) value of the score "
    r"(?P<score>\d+) back to a score"
)
def convert_back(context, display, score):
    c3l = _c3l()
    shown, maximum = _DISPLAYS[display]
    context.start = int(score)
    value = shown(c3l, context.start)
    context.quarter = c3l.to_fixed(value, 2)
    context.back = c3l.from_scale(value, maximum)


@then(r"the score comes back as (?P<score>\d+)")
def comes_back(context, score):
    assert context.back == int(score)


@then(r'the band changes from "(?P<before>[A-Za-z]+)" to "(?P<after>[A-Za-z]+)"')
def band_changes(context, before, after):
    c3l = _c3l()
    assert c3l.band(context.start) == before
    assert c3l.band(context.back) == after


def _band_shifts(c3l):
    shifts = {}
    for w in range(1, 351):
        back = c3l.from_scale(c3l.quarter_stars(w), 5)
        shifts[w] = c3l.BANDS.index(c3l.band(w)) - c3l.BANDS.index(c3l.band(back))
    return shifts


@then(
    r"the lowered scores from (?P<low>\d+) to (?P<high>\d+) run from (?P<first>\d+) to "
    r"(?P<last>\d+)"
)
def lowered_range(context, low, high, first, last):
    shifts = _band_shifts(_c3l())
    lowered = [w for w in range(int(low), int(high) + 1) if shifts[w] != 0]
    assert (min(lowered), max(lowered)) == (int(first), int(last))
    assert lowered == list(range(int(first), int(last) + 1))


@then(r"exactly 32 of the 350 scores come back one band lower")
def exactly_32(context):
    shifts = _band_shifts(_c3l())
    assert sum(1 for s in shifts.values() if s == 1) == 32


@then(r"no score comes back in a higher band")
def none_higher(context):
    assert all(s >= 0 for s in _band_shifts(_c3l()).values())


@then(r"no score moves by more than one band")
def none_more_than_one(context):
    assert all(s <= 1 for s in _band_shifts(_c3l()).values())