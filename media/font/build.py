"""Build the C3L star font with fontTools.

Usage: python media/font/build.py [OUTPUT.ttf]

Needs: pip install fonttools. The font draws digits and the slash as plain
outlines, and the text "N/350" is replaced by a row of five stars through two
GSUB lookups in the `liga` feature:
  1. a ligature lookup replaces the seven or fewer glyphs of "N/350" with one
     placeholder glyph, one per quarter-star value (20 of them);
  2. a multiple substitution replaces that placeholder with five star glyphs:
     full stars, then at most one partial star, then empty stars.
The star value comes from c3l.quarter_stars, so the font follows the reference
implementation. All outlines are drawn here from coordinates; no outline is
copied from another font. Author: WPTK. License: MIT.
"""

from __future__ import annotations

import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

UPM = 1000
DIGIT_NAMES = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
DIGIT_WIDTH = 560
STAR_WIDTH = 800
STAR_CENTRE = (400, 360)
STAR_OUTER = 380
STAR_INNER_RATIO = Fraction(382, 1000)  # inner/outer radius of a regular five-point star
HOLE_SCALE = 0.55  # size of the cut-out of an outline star, relative to the star

STAR_GLYPHS = ("star_full", "star_3q", "star_half", "star_q", "star_empty")
FILL = {"star_full": 1.0, "star_3q": 0.75, "star_half": 0.5, "star_q": 0.25, "star_empty": 0.0}
QUARTER_NAME = {0: "star_empty", 1: "star_q", 2: "star_half", 3: "star_3q"}

LICENSE_TEXT = (
    "MIT License. Copyright WPTK. Permission is hereby granted, free of charge, to any person "
    "obtaining a copy of this font, to deal in it without restriction, subject to the MIT License "
    "terms at https://opensource.org/license/mit."
)


# ---- the expected glyph strings, from the reference implementation ----

def star_string(quarters: int) -> tuple[str, ...]:
    """Five star glyph names for a value in quarter stars (1 to 20)."""
    full, part = divmod(quarters, 4)
    glyphs = ["star_full"] * full
    if part:
        glyphs.append(QUARTER_NAME[part])
    return tuple(glyphs + ["star_empty"] * (5 - len(glyphs)))


def expected_glyphs(score: int) -> tuple[str, ...]:
    """The five glyph names that "score/350" must shape to."""
    return star_string(int(c3l.quarter_stars(score) * 4))


def placeholder(quarters: int) -> str:
    return f"stars_{quarters:02d}"


def serialization_glyphs(score: int) -> list[str]:
    """Glyph names of the text "score/350" before substitution."""
    return [DIGIT_NAMES[int(ch)] if ch != "/" else "slash" for ch in c3l.serialize(score)]


# ---- outlines ----

Point = tuple[float, float]


def area(poly: list[Point]) -> float:
    return sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1])) / 2


def oriented(poly: list[Point], clockwise: bool) -> list[Point]:
    """Return the polygon wound clockwise (outer contour) or counter-clockwise (hole)."""
    if (area(poly) < 0) != clockwise:
        return poly[::-1]
    return poly


def rect(x0: float, y0: float, x1: float, y1: float) -> list[Point]:
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def star_polygon(scale: float = 1.0) -> list[Point]:
    cx, cy = STAR_CENTRE
    inner = float(STAR_INNER_RATIO)
    points = []
    for k in range(10):
        radius = STAR_OUTER * scale * (1 if k % 2 == 0 else inner)
        angle = math.pi / 2 + k * math.pi / 5
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return points


def clip(poly: list[Point], cut: float, keep_left: bool) -> list[Point]:
    """Sutherland-Hodgman clip against the vertical line x = cut."""
    def inside(p: Point) -> bool:
        return p[0] <= cut if keep_left else p[0] >= cut

    out: list[Point] = []
    for current, following in zip(poly, poly[1:] + poly[:1]):
        if inside(current):
            out.append(current)
        if inside(current) != inside(following):
            t = (cut - current[0]) / (following[0] - current[0])
            out.append((cut, current[1] + t * (following[1] - current[1])))
    return out


SEGMENTS = {  # seven-segment digits: a top, b top right, c bottom right, d bottom, e bottom left, f top left, g middle
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
}


def digit_contours(ch: str) -> list[list[Point]]:
    left, right, bottom, top, t = 70, DIGIT_WIDTH - 70, 0, 700, 90
    mid = (top + bottom) // 2
    boxes = {
        "a": rect(left, top - t, right, top),
        "d": rect(left, bottom, right, bottom + t),
        "g": rect(left, mid - t // 2, right, mid + t // 2),
        "f": rect(left, mid, left + t, top),
        "b": rect(right - t, mid, right, top),
        "e": rect(left, bottom, left + t, mid),
        "c": rect(right - t, bottom, right, mid),
    }
    return [boxes[s] for s in SEGMENTS[ch]]


def glyph_contours(name: str) -> list[list[Point]]:
    """Contours for a glyph, outer ones clockwise and holes counter-clockwise."""
    if name in DIGIT_NAMES:
        return [oriented(c, True) for c in digit_contours(str(DIGIT_NAMES.index(name)))]
    if name == "slash":
        return [oriented([(60, -40), (150, -40), (500, 740), (410, 740)], True)]
    if name == ".notdef":
        return [oriented(rect(60, 0, 440, 700), True), oriented(rect(120, 60, 380, 640), False)]
    if name in FILL:
        fill = FILL[name]
        outer = star_polygon()
        hole = star_polygon(HOLE_SCALE)
        xs = [p[0] for p in outer]
        if fill == 1.0:
            return [oriented(outer, True)]
        if fill == 0.0:
            return [oriented(outer, True), oriented(hole, False)]
        cut = min(xs) + fill * (max(xs) - min(xs))
        contours = [
            oriented(clip(outer, cut, True), True),
            oriented(clip(outer, cut, False), True),
            oriented(clip(hole, cut, False), False),
        ]
        return [c for c in contours if len(c) >= 3]
    return []


def advance(name: str) -> int:
    if name in DIGIT_NAMES:
        return DIGIT_WIDTH
    if name == "slash":
        return 520
    if name.startswith("star"):
        return STAR_WIDTH
    if name in ("space",):
        return 300
    if name == ".notdef":
        return 500
    return 0


# ---- the font ----

def feature_code() -> str:
    lig, expand = [], []
    for quarters in range(1, 21):
        score_values = [s for s in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1)
                        if int(c3l.quarter_stars(s) * 4) == quarters]
        for score in score_values:
            lig.append(f"    sub {' '.join(serialization_glyphs(score))} by {placeholder(quarters)};")
        expand.append(f"    sub {placeholder(quarters)} by {' '.join(star_string(quarters))};")
    return (
        "languagesystem DFLT dflt;\n"
        "languagesystem latn dflt;\n"
        "lookup c3l_ligature {\n" + "\n".join(lig) + "\n} c3l_ligature;\n"
        "lookup c3l_expand {\n" + "\n".join(expand) + "\n} c3l_expand;\n"
        "feature liga {\n    lookup c3l_ligature;\n    lookup c3l_expand;\n} liga;\n"
    )


def build(output: Path) -> None:
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    placeholders = [placeholder(q) for q in range(1, 21)]
    order = [".notdef", "space", *DIGIT_NAMES, "slash", *STAR_GLYPHS, *placeholders]
    cmap = {0x20: "space", 0x2F: "slash"}
    cmap.update({0x30 + i: DIGIT_NAMES[i] for i in range(10)})

    glyphs = {}
    for name in order:
        pen = TTGlyphPen(None)
        for contour in glyph_contours(name):
            pen.moveTo(tuple(round(v) for v in contour[0]))
            for point in contour[1:]:
                pen.lineTo(tuple(round(v) for v in point))
            pen.closePath()
        glyphs[name] = pen.glyph()

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    table = fb.font["glyf"]
    metrics = {}
    for name in order:
        glyph = table[name]
        glyph.recalcBounds(table)
        metrics[name] = (advance(name), getattr(glyph, "xMin", 0))
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable(
        {
            "familyName": "C3L Stars",
            "styleName": "Regular",
            "uniqueFontIdentifier": "WPTK;C3L-Stars-Regular",
            "fullName": "C3L Stars Regular",
            "psName": "C3LStars-Regular",
            "version": "Version 1.000",
            "copyright": "Copyright WPTK. Licensed under the MIT License.",
            "licenseDescription": LICENSE_TEXT,
            "licenseInfoURL": "https://opensource.org/license/mit",
        }
    )
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200,
                sxHeight=500, sCapHeight=700)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, feature_code())
    fb.save(str(output))


if __name__ == "__main__":
    build(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "c3l-stars.ttf"))
