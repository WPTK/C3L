"""Check that the computed numbers in metanorma/c3l.adoc match the implementation.

Metanorma cannot be compiled on every machine, so this test reads the AsciiDoc
source directly. CHECKS below is an explicit table of (pattern, expression)
pairs. The pattern is a regular expression with exactly one capture group; it
has to match somewhere in the document, and the captured text has to equal the
string form of the expression evaluated against the reference implementation.

A second group of tests checks that every delimited block (tables, examples,
[stem] blocks) is closed, since the document cannot be compiled locally.
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ADOC = Path(__file__).resolve().parent.parent / "metanorma" / "c3l.adoc"
TEXT = ADOC.read_text(encoding="utf-8")


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range, len=len)


def band_row(name, index):
    return rf"\| {name} \|" + r" (\d+) \|" * index + r" (\d+) \|"


def scale_row(label):
    return rf"^\| {re.escape(label)} \|.*\| (\S+?)%?$"


LOWERED = "[w for w in range(%d, %d) if band(from_scale(quarter_stars(w), 5)) != band(w)]"


CHECKS = [
    # Band table: lowest and highest score of each band.
    *[
        (rf"\| {name} \| (\d+) \| \d+ \|", f"band_range({name!r})[0]")
        for name in c3l.BANDS
    ],
    *[
        (rf"\| {name} \| \d+ \| (\d+) \|", f"band_range({name!r})[1]")
        for name in c3l.BANDS
    ],
    # Band boundaries.
    (r"70 is (\w+)\. 71 / 70", "band(70)"),
    (r"so 71 is (\w+)\. In the same way", "band(71)"),
    (r"140 is (\w+) and 141", "band(140)"),
    (r"141 is (\w+),", "band(141)"),
    (r"210 is (\w+) and 211", "band(210)"),
    (r"211 is (\w+), and 280", "band(211)"),
    (r"280 is (\w+) and 281", "band(280)"),
    (r"281 is (\w+)\.\n", "band(281)"),
    # Rounding.
    (r"262\.5 rounds to (\d+), and", "round_half_up('262.5')"),
    (r"and 2\.5 rounds to (\d+)\.", "round_half_up('2.5')"),
    # Parsing table.
    (r'\| "267/350" \| (\w+) \|', "parse('267/350')"),
    (r'\| "1/350" \| (\w+) \|', "parse('1/350')"),
    (r'\| "350/350" \| (\w+) \|', "parse('350/350')"),
    (r'\| "0/350" \| (\w+) \|', "parse_result('0/350')"),
    (r'\| "0267/350" \| (\w+) \|', "parse_result('0267/350')"),
    (r'\| "351/350" \| (\w+) \|', "parse_result('351/350')"),
    (r'\| "267/100" \| (\w+) \|', "parse_result('267/100')"),
    (r'\| "267" \| (\w+) \|', "parse_result('267')"),
    (r'\| "267 / 350" \| (\w+) \|', "parse_result('267 / 350')"),
    (r'\| "267\.0/350" \| (\w+) \|', "parse_result('267.0/350')"),
    # Aggregation.
    (r"the aggregate is (\d+)\.\n\nThe mean of 70", "aggregate([267, 280])"),
    (r"so the aggregate is (\d+)\. One Poor", "aggregate([70, 71])"),
    (r"aggregate to (\w+)\.\n", "band(aggregate([70, 71]))"),
    (r"267, 300 and 141 is exactly (\d+)\.", "aggregate([267, 300, 141])"),
    (r"267 and 280: mean 273\.5, aggregate (\d+)\.", "aggregate([267, 280])"),
    (r"1 and 2: mean 1\.5, aggregate (\d+)\.", "aggregate([1, 2])"),
    (r"262 and 263: mean 262\.5, aggregate (\d+)\.", "aggregate([262, 263])"),
    (r"1 and 350: mean 175\.5, aggregate (\d+)\.", "aggregate([1, 350])"),
    # Conversion from a reference scale.
    (r"262\.5, which goes up to (\d+)\.", "from_scale('7.5', 10)"),
    (r"which is raised to (\d+)\.", "from_scale(0, 5)"),
    # Common reference scales table, column "267 is".
    (scale_row("5-star"), "to_fixed(to_scale(267, 5), 2)"),
    (scale_row("10-point (IMDb-style)"), "to_fixed(to_scale(267, 10), 2)"),
    (scale_row("100-point (Metacritic-style)"), "to_fixed(to_scale(267, 100), 2)"),
    (scale_row("Percentage"), "to_fixed(to_scale(267, 100), 2)"),
    (scale_row("4.0 scale (GPA-style)"), "to_fixed(to_scale(267, 4), 2)"),
    (scale_row("3-star"), "to_fixed(to_scale(267, 3), 2)"),
    # Rounded variants: clamp and half-star notes.
    (
        r"scores from 1 to (\d+) have a half-star value of 0",
        "max(w for w in range(1, 351) if half_stars(w) == 0)",
    ),
    (r"converting it back gives (\d+)\.\n", "from_scale(0, 5)"),
    (
        r"only changes the result for C3L scores from (\d+) to \d+,",
        "min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)",
    ),
    (
        r"only changes the result for C3L scores from \d+ to (\d+),",
        "max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)",
    ),
    (r"A C3L score of 9 already reaches ([\d.]+) by", "to_fixed(quarter_stars(9), 2)"),
    (r"350, is exactly ([\d.]+)\.", "to_fixed(quarter_stars(350), 2)"),
    # Annex A: the score 267.
    (r"so its band is number 4, (\w+) \(", "band(267)"),
    (r"Good \((\d+) to \d+\)", "band_range('Good')[0]"),
    (r"Good \(\d+ to (\d+)\)", "band_range('Good')[1]"),
    (r'It serializes as "(\S+)"\.', "serialize(267)"),
    (r"5-star: 267 / 70 = (\S+)", "to_fixed(to_scale(267, 5), 2)"),
    (r"10-point: 267 / 35 = (\S+)", "to_fixed(to_scale(267, 10), 2)"),
    (r"100-point: 267 / 3\.5 = (\S+)", "to_fixed(to_scale(267, 100), 2)"),
    (r"^\* Percentage: (\S+?)%", "to_fixed(to_scale(267, 100), 2)"),
    (r"4\.0 scale: 267 / 87\.5 = (\S+)", "to_fixed(to_scale(267, 4), 2)"),
    (r"3-star: 3 x 267 / 350 = (\S+)", "to_fixed(to_scale(267, 3), 2)"),
    (r"Raw 5-star value: 267 / 70 = (\S+)", "to_fixed(to_scale(267, 5), 4)"),
    (r"Half-stars: 2 x the raw value = ([\d.]+),", "to_fixed(to_scale(267, 5) * 2, 4)"),
    (r"which rounds to (\d+), and 8 / 2", "round_half_up(to_scale(267, 5) * 2)"),
    (r"and 8 / 2 = (\S+)", "to_fixed(half_stars(267), 1)"),
    (r"Quarter-stars: 4 x the raw value = ([\d.]+),", "to_fixed(to_scale(267, 5) * 4, 4)"),
    (r"which rounds to (\d+), and 15 / 4", "round_half_up(to_scale(267, 5) * 4)"),
    (r"and 15 / 4 = (\S+)", "to_fixed(quarter_stars(267), 2)"),
    (r"10-point with one decimal: 267 / 35 = ([\d.]+),", "to_fixed(to_scale(267, 10), 4)"),
    (r"shown as ([\d.]+)\n\* 100-point integer", "to_fixed(ten_point(267), 1)"),
    (r"100-point integer: 267 / 3\.5 = ([\d.]+),", "to_fixed(to_scale(267, 100), 4)"),
    (r"shown as (\d+)\n\n\[\[example-round-trip", "hundred_point(267)"),
    # Quarter-star round trip: the scores that come back one band lower.
    (r"Of the 350 C3L scores, (\d+) come back one band lower", f"len({LOWERED % (1, 351)})"),
    (r"lower: (\d+) to 78, 141 to 148, 211 to 218 and 281 to 288", f"min({LOWERED % (71, 141)})"),
    (r"lower: 71 to (\d+), 141 to 148, 211 to 218 and 281 to 288", f"max({LOWERED % (71, 141)})"),
    (r"lower: 71 to 78, (\d+) to 148, 211 to 218 and 281 to 288", f"min({LOWERED % (141, 211)})"),
    (r"lower: 71 to 78, 141 to (\d+), 211 to 218 and 281 to 288", f"max({LOWERED % (141, 211)})"),
    (r"lower: 71 to 78, 141 to 148, (\d+) to 218 and 281 to 288", f"min({LOWERED % (211, 281)})"),
    (r"lower: 71 to 78, 141 to 148, 211 to (\d+) and 281 to 288", f"max({LOWERED % (211, 281)})"),
    (r"lower: 71 to 78, 141 to 148, 211 to 218 and (\d+) to 288", f"min({LOWERED % (281, 351)})"),
    (r"lower: 71 to 78, 141 to 148, 211 to 218 and 281 to (\d+)", f"max({LOWERED % (281, 351)})"),
    (r"first eight scores of the (\w+), Average, Good and Excellent bands", "band(71)"),
    (r"first eight scores of the Fair, (\w+), Good and Excellent bands", "band(141)"),
    (r"first eight scores of the Fair, Average, (\w+) and Excellent bands", "band(211)"),
    (r"first eight scores of the Fair, Average, Good and (\w+) bands", "band(281)"),
    (r"\* 71 is (\w+) and shows as", "band(71)"),
    (r"71 is \w+ and shows as ([\d.]+) quarter-stars", "to_fixed(quarter_stars(71), 2)"),
    (r"Converting 1 star back gives (\d+), which is", "from_scale(quarter_stars(71), 5)"),
    (r"gives \d+, which is (\w+)\. A quarter-star round trip", "band(from_scale(quarter_stars(71), 5))"),
    (r"lowers the band for (\d+) of the 350 C3L scores", f"len({LOWERED % (1, 351)})"),
    # Annex A: round trips and the bottom of the scale.
    (r"7\.5 out of 10 converts to 350 x 0\.75 = 262\.5, which is (\d+)\.", "from_scale('7.5', 10)"),
    (r"267 shows as ([\d.]+) quarter-stars", "to_fixed(quarter_stars(267), 2)"),
    (r"350 x 0\.75 = 262\.5, which is (\d+), not 267", "from_scale(quarter_stars(267), 5)"),
    (r"not 267\. Both are (\w+)\.", "band(from_scale(quarter_stars(267), 5))"),
    (r"267 shows as ([\d.]+) half-stars", "to_fixed(half_stars(267), 1)"),
    (r"Converting 4 stars back gives (\d+)\.", "from_scale(half_stars(267), 5)"),
    (r"267 shows as (\d+) out of 100", "hundred_point(267)"),
    (r"Converting 76 back gives (\d+)\.", "from_scale(hundred_point(267), 100)"),
    (r"5 / 70 = ([\d.]+) stars", "to_fixed(to_scale(5, 5), 4)"),
    (r"the clamp raises it to (\d\.\d+)\.", "to_fixed(quarter_stars(5), 2)"),
    (r"350 x 0\.05 = 17\.5, which is (\d+)\.", "from_scale('0.25', 5)"),
    (r"any reference scale gives (\d+), never 0", "from_scale(0, 100)"),
]
CHECKS = [(p, e) for p, e in CHECKS if e is not None]


def test_enough_checks():
    assert len(CHECKS) >= 25


@pytest.mark.parametrize("pattern, expression", CHECKS)
def test_adoc_number(pattern, expression):
    match = re.search(pattern, TEXT, re.MULTILINE)
    assert match, f"pattern not found in {ADOC.name}: {pattern}"
    # eval is deliberate: the expressions are in this file, never user input,
    # and builtins are stripped down to max/min/range.
    result = eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    assert match.group(1) == str(result)


def test_clamp_range_matches_implementation():
    clamped = [w for w in range(1, 351) if round_zero_quarters(w)]
    assert (min(clamped), max(clamped)) == (1, 8)


def round_zero_quarters(score):
    return c3l.round_half_up(c3l.to_scale(score, 5) * 4) == 0


# Structural checks. Block delimiters have to pair up, or Metanorma will
# swallow the rest of the document into one block.

LINES = TEXT.splitlines()
TABLE_START = re.compile(r"^\|===+$")
EXAMPLE_FENCE = re.compile(r"^====+$")
STEM_FENCE = re.compile(r"^\+\+\+\+$")


def count(regex):
    return sum(1 for line in LINES if regex.match(line))


def test_tables_are_closed():
    assert count(TABLE_START) % 2 == 0
    assert count(TABLE_START) >= 6


def test_example_blocks_are_closed():
    assert count(EXAMPLE_FENCE) % 2 == 0
    assert count(EXAMPLE_FENCE) >= 8


def test_stem_blocks_are_closed():
    assert count(STEM_FENCE) % 2 == 0
    stems = sum(1 for line in LINES if line == "[stem]")
    assert stems >= 4
    assert count(STEM_FENCE) == 2 * stems


def test_block_attributes_are_followed_by_their_fence():
    for number, line in enumerate(LINES):
        if line == "[stem]":
            assert LINES[number + 1] == "++++", number + 1
        if line == "[example]":
            assert LINES[number + 1] == "====", number + 1


def test_every_cross_reference_has_an_anchor():
    anchors = set(re.findall(r"^\[\[([A-Za-z][\w-]*)\]\]$", TEXT, re.MULTILINE))
    references = set(re.findall(r"<<([A-Za-z][\w-]*)>>", TEXT))
    assert references - anchors == set()


def test_inline_stem_brackets_balance():
    for number, line in enumerate(LINES, 1):
        for body in re.findall(r"stem:\[([^\n]*?)\](?=[^\]]|$)", line):
            assert body.count("(") == body.count(")"), (number, body)
