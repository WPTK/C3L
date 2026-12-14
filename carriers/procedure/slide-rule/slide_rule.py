"""Printable paper slide rules for C3L, as SVG, generated and checked with the standard library.

Linear rule: 1 SVG unit = 0.1 mm, one score = 6 units, so the C3L scale (0 to 350) is 2100 units = 210 mm.
The C3L scale and the quarter-star scale (0 to 5 in steps of 1/4) are aligned: 5 stars = 350 points, so a
quarter-star step is 17.5 points = 105 units, and the star tick for n quarter-stars sits at the x of the score 35n/2.

Circular rule: angles run clockwise from the top. Score W is at 360 W / 350 degrees, n quarter-stars at 18 n degrees.

Usage: python slide_rule.py OUT_DIR   (writes the two SVG files)
"""

from __future__ import annotations

import math
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

X0 = 150
UNIT = 6  # units per score
STAR_UNIT = 105  # units per quarter-star
FONT = 'font-family="Helvetica, Arial, sans-serif"'
SVG_NS = "{http://www.w3.org/2000/svg}"
BANDS = ("Poor", "Fair", "Average", "Good", "Excellent")
FILLS = ("#f2f2f2", "#d9d9d9")
LINEAR_NAME = "c3l-slide-rule.svg"
CIRCULAR_NAME = "c3l-slide-rule-circular.svg"

CX = CY = 500
R_SCORE = 460  # outer ring: the tick base line of the C3L scale
R_STAR = 300  # inner ring: the tick base line of the quarter-star scale
TICK_LEN = {"minor": 14, "five": 24, "ten": 36, "band": 52}
STAR_LEN = {"quarter": 20, "half": 34, "whole": 52}


def _kind(w: int) -> str:
    if w % 70 == 0:
        return "band"
    if w % 10 == 0:
        return "ten"
    return "five" if w % 5 == 0 else "minor"


def render_linear() -> str:
    top, base_a, base_b = 80, 200, 330  # strip A spans 80..200, strip B 200..330
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="240mm" height="36mm" viewBox="0 0 2400 360" {FONT}>',
        '<title>C3L slide rule</title>',
        '<rect width="2400" height="360" fill="#ffffff"/>',
        '<g id="bands">',
    ]
    for k in range(5):
        x = X0 + 420 * k + 3  # a score cell is 6 units wide and centred on its tick
        out.append(
            f'<rect class="band" data-band="{BANDS[k]}" x="{x}" y="{top}" width="420" height="{base_a - top}" '
            f'fill="{FILLS[k % 2]}" stroke="none"/>'
        )
    out.append("</g>")
    out.append(f'<rect id="frame-a" x="{X0 + 3}" y="{top}" width="2100" height="{base_a - top}" '
               'fill="none" stroke="#000000" stroke-width="1"/>')
    out.append('<g id="c3l-scale" stroke="#000000" stroke-width="1">')
    for w in range(1, 351):
        x = X0 + UNIT * w
        length = TICK_LEN[_kind(w)]
        out.append(f'<line class="tick" data-scale="c3l" data-value="{w}" x1="{x}" y1="{base_a}" x2="{x}" y2="{base_a - length}"/>')
    out.append("</g>")
    out.append(f'<g id="c3l-labels" fill="#000000" font-size="20" text-anchor="middle">')
    for w in range(10, 351, 10):
        out.append(f'<text x="{X0 + UNIT * w}" y="{base_a - 60}">{w}</text>')
    for k in range(5):
        out.append(f'<text x="{X0 + 420 * k + 213}" y="{top + 18}" font-size="22" font-weight="bold">{BANDS[k]}</text>')
    out.append("</g>")
    out.append(f'<text x="{X0 - 20}" y="{base_a - 8}" font-size="20" text-anchor="end">C3L</text>')
    # Strip B, the slide: quarter-stars.
    out.append(f'<rect id="frame-b" x="{X0}" y="{base_a}" width="2100" height="{base_b - base_a}" fill="#ffffff" stroke="#000000" stroke-width="1"/>')
    out.append('<g id="star-scale" stroke="#000000" stroke-width="1">')
    for n in range(0, 21):
        x = X0 + STAR_UNIT * n
        kind = "whole" if n % 4 == 0 else "half" if n % 2 == 0 else "quarter"
        out.append(f'<line class="tick" data-scale="stars" data-quarters="{n}" x1="{x}" y1="{base_a}" x2="{x}" y2="{base_a + STAR_LEN[kind]}"/>')
    out.append("</g>")
    out.append('<g id="star-labels" fill="#000000" font-size="22" text-anchor="middle">')
    for s in range(0, 6):
        out.append(f'<text x="{X0 + 420 * s}" y="{base_a + 82}">{s}</text>')
    out.append("</g>")
    out.append(f'<text x="{X0 - 20}" y="{base_a + 30}" font-size="20" text-anchor="end">Stars</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _polar(radius: float, degrees: float) -> tuple[str, str]:
    t = math.radians(degrees)
    return f"{CX + radius * math.sin(t):.3f}", f"{CY - radius * math.cos(t):.3f}"


def render_circular() -> str:
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="200mm" viewBox="0 0 1000 1000" {FONT}>',
        '<title>C3L circular slide rule</title>',
        '<rect width="1000" height="1000" fill="#ffffff"/>',
        f'<circle id="outer" cx="{CX}" cy="{CY}" r="{R_SCORE}" fill="none" stroke="#000000" stroke-width="1.5"/>',
        f'<circle id="inner" cx="{CX}" cy="{CY}" r="{R_STAR}" fill="none" stroke="#000000" stroke-width="1.5"/>',
        f'<circle id="pin" cx="{CX}" cy="{CY}" r="4" fill="#000000"/>',
        '<g id="c3l-scale" stroke="#000000" stroke-width="1">',
    ]
    for w in range(1, 351):
        deg = Fraction(360 * w, 350)
        x1, y1 = _polar(R_SCORE, float(deg))
        x2, y2 = _polar(R_SCORE - TICK_LEN[_kind(w)], float(deg))
        out.append(f'<line class="tick" data-scale="c3l" data-value="{w}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    out.append("</g>")
    out.append('<g id="c3l-labels" fill="#000000" font-size="16" text-anchor="middle" dominant-baseline="middle">')
    for w in range(10, 351, 10):
        x, y = _polar(R_SCORE - 70, float(Fraction(360 * w, 350)))
        out.append(f'<text x="{x}" y="{y}">{w}</text>')
    out.append("</g>")
    out.append('<g id="star-scale" stroke="#000000" stroke-width="1">')
    for n in range(0, 20):
        kind = "whole" if n % 4 == 0 else "half" if n % 2 == 0 else "quarter"
        x1, y1 = _polar(R_STAR, 18 * n)
        x2, y2 = _polar(R_STAR - STAR_LEN[kind], 18 * n)
        out.append(f'<line class="tick" data-scale="stars" data-quarters="{n}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    out.append("</g>")
    out.append('<g id="star-labels" fill="#000000" font-size="22" text-anchor="middle" dominant-baseline="middle">')
    for s in range(0, 5):
        x, y = _polar(R_STAR - 80, 72 * s)
        out.append(f'<text x="{x}" y="{y}">{s}</text>')
    out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _ticks(svg_text: str):
    root = ET.fromstring(svg_text)
    return [e for e in root.iter(SVG_NS + "line") if e.get("class") == "tick"]


def verify_linear(svg_text: str, c3l) -> list[str]:
    """Check every tick x against the exact conversion; returns a list of problems (empty if fine)."""
    problems = []
    ticks = _ticks(svg_text)
    c3l_ticks = [t for t in ticks if t.get("data-scale") == "c3l"]
    star_ticks = [t for t in ticks if t.get("data-scale") == "stars"]
    if sorted(int(t.get("data-value")) for t in c3l_ticks) != list(range(1, 351)):
        problems.append("c3l ticks are not exactly 1..350")
    if sorted(int(t.get("data-quarters")) for t in star_ticks) != list(range(0, 21)):
        problems.append("star ticks are not exactly 0..20 quarter-stars")
    c3l_x = {}
    for t in c3l_ticks:
        w = int(t.get("data-value"))
        x = Fraction(t.get("x1"))
        c3l_x[w] = x
        # Exact conversion: W points is W*5/350 stars, that is 4 * that many quarter-stars, 105 units each.
        want = X0 + STAR_UNIT * 4 * c3l.to_scale(w, 5)
        if x != want or Fraction(t.get("x2")) != x:
            problems.append(f"c3l tick {w}: x {x}, exact {want}")
    for t in star_ticks:
        n = int(t.get("data-quarters"))
        x = Fraction(t.get("x1"))
        stars = Fraction(n, 4)
        w = 350 * stars / 5  # exact score at this many stars; may be a half score
        if x != X0 + UNIT * w:
            problems.append(f"star tick {n}: x {x}, exact {X0 + UNIT * w}")
        if w.denominator == 1 and 1 <= w <= 350 and c3l_x[int(w)] != x:
            problems.append(f"star tick {n} does not line up with score {w}")
    root = ET.fromstring(svg_text)
    bands = [e for e in root.iter(SVG_NS + "rect") if e.get("class") == "band"]
    if [b.get("data-band") for b in bands] != list(BANDS):
        problems.append("band rectangles are not the five bands in order")
    for k, b in enumerate(bands):
        first, last = 70 * k + 1, 70 * (k + 1)
        lo, hi = Fraction(b.get("x")), Fraction(b.get("x")) + Fraction(b.get("width"))
        if not (lo < c3l_x[first] and c3l_x[last] < hi and lo > c3l_x.get(first - 1, lo - 1) and hi < c3l_x.get(last + 1, hi + 1)):
            problems.append(f"band {BANDS[k]} does not hold exactly scores {first}..{last}")
    return problems


def _angle(cx: float, cy: float, x: float, y: float) -> float:
    return math.degrees(math.atan2(x - cx, cy - y)) % 360


def verify_circular(svg_text: str, c3l) -> list[str]:
    problems = []
    ticks = _ticks(svg_text)
    if len([t for t in ticks if t.get("data-scale") == "c3l"]) != 350:
        problems.append("need 350 c3l ticks")
    if len([t for t in ticks if t.get("data-scale") == "stars"]) != 20:
        problems.append("need 20 star ticks")
    for t in ticks:
        x1, y1, x2, y2 = (float(t.get(k)) for k in ("x1", "y1", "x2", "y2"))
        if t.get("data-scale") == "c3l":
            w = int(t.get("data-value"))
            # exact angle: 360 degrees for 350 points
            want = float(Fraction(360, 350) * w) % 360
            base = R_SCORE
        else:
            n = int(t.get("data-quarters"))
            # n quarter-stars is the score 35n/2, whose exact angle is 360/350 * 35n/2 = 18n
            want = float(Fraction(360, 350) * Fraction(35 * n, 2)) % 360
            base = R_STAR
        for (x, y) in ((x1, y1), (x2, y2)):
            diff = abs((_angle(CX, CY, x, y) - want + 180) % 360 - 180)
            if diff > 0.01:
                problems.append(f"{t.get('data-scale')} tick off by {diff:.4f} degrees: {dict(t.attrib)}")
                break
        r1 = math.hypot(x1 - CX, y1 - CY)
        if abs(r1 - base) > 0.01:
            problems.append(f"tick radius {r1} instead of {base}")
    return problems


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / LINEAR_NAME).write_text(render_linear(), encoding="utf-8", newline="\n")
    (out / CIRCULAR_NAME).write_text(render_circular(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent))
