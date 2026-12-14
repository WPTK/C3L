"""A printable lookup wheel (volvelle) for C3L bands, as SVG, generated and checked with the standard library.

Angles run clockwise from the top. The score W occupies the cell from 360 (W-1)/350 to 360 W/350 degrees, so band k
(scores 70 (k-1)+1 to 70 k) is exactly the sector from 72 (k-1) to 72 k degrees.

Left of the sheet: the base disc. Outer ring: a boundary line for every score and a label for every fifth score.
Inner ring: the five band sectors, each in its own grey, named.
Right of the sheet: the pointer disc. It has a pointer and a window one score wide. Pin it over the base disc, turn the
pointer to a score, and the shade seen in the window is the band.

Usage: python volvelle.py OUT_DIR
"""

from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"
FONT = 'font-family="Helvetica, Arial, sans-serif"'
NAME = "c3l-volvelle.svg"
BANDS = ("Poor", "Fair", "Average", "Good", "Excellent")
FILLS = ("#ffffff", "#e0e0e0", "#bdbdbd", "#8a8a8a", "#4d4d4d")
TEXT = ("#000000", "#000000", "#000000", "#ffffff", "#ffffff")
BASE = (500, 500)
TOP = (1500, 500)
R_OUT, R_SCORE_IN, R_BAND_IN = 480, 400, 300
R_DISC = 400
CELL = Fraction(360, 350)


def _pt(center, radius, degrees) -> tuple[str, str]:
    t = math.radians(float(degrees))
    return f"{center[0] + radius * math.sin(t):.3f}", f"{center[1] - radius * math.cos(t):.3f}"


def _sector(center, r_out, r_in, a0, a1) -> str:
    ox0, oy0 = _pt(center, r_out, a0)
    ox1, oy1 = _pt(center, r_out, a1)
    ix1, iy1 = _pt(center, r_in, a1)
    ix0, iy0 = _pt(center, r_in, a0)
    large = 1 if (a1 - a0) > 180 else 0
    return (f"M {ox0} {oy0} A {r_out} {r_out} 0 {large} 1 {ox1} {oy1} "
            f"L {ix1} {iy1} A {r_in} {r_in} 0 {large} 0 {ix0} {iy0} Z")


def render() -> str:
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="200mm" height="100mm" viewBox="0 0 2000 1000" {FONT}>',
        "<title>C3L band lookup wheel</title>",
        '<rect width="2000" height="1000" fill="#ffffff"/>',
        '<g id="base">',
        f'<circle cx="{BASE[0]}" cy="{BASE[1]}" r="{R_OUT}" fill="#ffffff" stroke="#000000" stroke-width="2"/>',
        f'<circle cx="{BASE[0]}" cy="{BASE[1]}" r="{R_SCORE_IN}" fill="none" stroke="#000000" stroke-width="1"/>',
    ]
    for k in range(5):
        out.append(
            f'<path class="band" data-band="{BANDS[k]}" data-start="{72 * k}" data-end="{72 * (k + 1)}" '
            f'd="{_sector(BASE, R_SCORE_IN, R_BAND_IN, 72 * k, 72 * (k + 1))}" fill="{FILLS[k]}" stroke="#000000" stroke-width="1.5"/>'
        )
    out.append('<g id="band-names" font-size="26" font-weight="bold" text-anchor="middle" dominant-baseline="middle">')
    for k in range(5):
        x, y = _pt(BASE, (R_SCORE_IN + R_BAND_IN) / 2, 72 * k + 36)
        rot = (72 * k + 36) if 72 * k + 36 < 90 or 72 * k + 36 > 270 else (72 * k + 36 + 180)
        out.append(f'<text class="band-name" x="{x}" y="{y}" fill="{TEXT[k]}" transform="rotate({rot} {x} {y})">{BANDS[k]}</text>')
    out.append("</g>")
    out.append('<g id="score-edges" stroke="#000000" stroke-width="1">')
    for w in range(1, 351):
        deg = (w - 1) * CELL
        length = 28 if w % 10 == 1 else 18 if w % 5 == 1 else 10
        x1, y1 = _pt(BASE, R_OUT, deg)
        x2, y2 = _pt(BASE, R_OUT - length, deg)
        out.append(f'<line class="edge" data-cell="{w}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    out.append("</g>")
    out.append('<g id="score-labels" font-size="15" text-anchor="middle" dominant-baseline="middle" fill="#000000">')
    for w in range(5, 351, 5):
        deg = (w - Fraction(1, 2)) * CELL
        x, y = _pt(BASE, R_OUT - 50, deg)
        rot = float(deg) if deg < 180 else float(deg) - 180
        out.append(f'<text class="label" data-score="{w}" x="{x}" y="{y}" transform="rotate({rot:.3f} {x} {y})">{w}</text>')
    out.append("</g></g>")

    out.append('<g id="pointer-disc">')
    out.append(f'<circle class="disc" cx="{TOP[0]}" cy="{TOP[1]}" r="{R_DISC}" fill="#f2f2f2" stroke="#000000" stroke-width="2" stroke-dasharray="12 6"/>')
    half = CELL / 2
    out.append(f'<path class="window" data-center="0" data-width="{float(CELL):.6f}" '
               f'd="{_sector(TOP, 390, 310, -half, half)}" fill="#ffffff" stroke="#000000" stroke-width="1.5"/>')
    tip = _pt(TOP, 470, 0)
    left = _pt(TOP, R_DISC, -3)
    right = _pt(TOP, R_DISC, 3)
    out.append(f'<path class="pointer" data-angle="0" d="M {tip[0]} {tip[1]} L {left[0]} {left[1]} L {right[0]} {right[1]} Z" '
               'fill="#000000" stroke="#000000" stroke-width="1"/>')
    out.append(f'<circle class="pin" cx="{TOP[0]}" cy="{TOP[1]}" r="6" fill="#ffffff" stroke="#000000" stroke-width="2"/>')
    out.append(f'<text x="{TOP[0]}" y="{TOP[1] + 120}" font-size="24" text-anchor="middle" fill="#000000">Pointer disc</text>')
    out.append("</g>")
    out.append(f'<text x="{BASE[0]}" y="{BASE[1] + 6}" font-size="30" text-anchor="middle" fill="#000000">C3L</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _angle(center, x, y) -> float:
    return math.degrees(math.atan2(x - center[0], center[1] - y)) % 360


def _diff(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def verify(svg_text: str, c3l) -> list[str]:
    """Check the geometry; returns a list of problems (empty if fine)."""
    problems = []
    root = ET.fromstring(svg_text)
    edges = [e for e in root.iter(SVG_NS + "line") if e.get("class") == "edge"]
    if sorted(int(e.get("data-cell")) for e in edges) != list(range(1, 351)):
        problems.append("need one edge for each cell 1..350")
    for e in edges:
        w = int(e.get("data-cell"))
        want = float((w - 1) * CELL)
        got = _angle(BASE, float(e.get("x1")), float(e.get("y1")))
        if _diff(got, want) > 0.01:
            problems.append(f"edge {w}: angle {got:.4f}, exact {want:.4f}")
    labels = [t for t in root.iter(SVG_NS + "text") if t.get("class") == "label"]
    if [int(t.get("data-score")) for t in labels] != list(range(5, 351, 5)) or [t.text for t in labels] != [str(w) for w in range(5, 351, 5)]:
        problems.append("labels are not 5, 10, ..., 350")
    sectors = [p for p in root.iter(SVG_NS + "path") if p.get("class") == "band"]
    if [p.get("data-band") for p in sectors] != list(BANDS):
        problems.append("sectors are not the five bands in order")
    if len({p.get("fill") for p in sectors}) != 5:
        problems.append("the five band shades are not distinct")
    spans = []
    for p in sectors:
        nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", p.get("d"))]
        # M ox0 oy0 A r r 0 large 1 ox1 oy1 L ix1 iy1 A r r 0 large 0 ix0 iy0 Z
        ox0, oy0, ox1, oy1 = nums[0], nums[1], nums[7], nums[8]
        a0, a1 = _angle(BASE, ox0, oy0), _angle(BASE, ox1, oy1) % 360
        spans.append((float(p.get("data-start")), float(p.get("data-end"))))
        if _diff(a0, float(p.get("data-start"))) > 0.01 or _diff(a1, float(p.get("data-end"))) > 0.01:
            problems.append(f"sector {p.get('data-band')} path does not match its data attributes")
    for w in range(1, 351):
        centre = float((w - Fraction(1, 2)) * CELL)
        k = c3l.BANDS.index(c3l.band(w))
        lo, hi = spans[k]
        if not lo < centre < hi:
            problems.append(f"score {w} (cell centre {centre:.3f}) is outside the {c3l.band(w)} sector")
            break
    for t in labels:
        w = int(t.get("data-score"))
        got = _angle(BASE, float(t.get("x")), float(t.get("y")))
        want = float((w - Fraction(1, 2)) * CELL)
        if _diff(got, want) > 0.01:
            problems.append(f"label {w}: angle {got:.4f}, exact {want:.4f}")
    window = [p for p in root.iter(SVG_NS + "path") if p.get("class") == "window"]
    if len(window) != 1:
        problems.append("need one window")
    else:
        nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", window[0].get("d"))]
        a0 = _angle(TOP, nums[0], nums[1])
        a1 = _angle(TOP, nums[7], nums[8])
        width = (a1 - a0 + 180) % 360 - 180
        if abs(width - float(CELL)) > 0.01:
            problems.append(f"window is {width:.4f} degrees wide, one score is {float(CELL):.4f}")
        if _diff(a0 + width / 2, 0) > 0.01:
            problems.append("window is not centred on the pointer")
    pointer = [p for p in root.iter(SVG_NS + "path") if p.get("class") == "pointer"]
    if len(pointer) != 1:
        problems.append("need one pointer")
    else:
        nums = [float(n) for n in re.findall(r"-?\d+\.?\d*", pointer[0].get("d"))]
        if _diff(_angle(TOP, nums[0], nums[1]), 0) > 0.01:
            problems.append("pointer tip is not at angle 0")
    return problems


def main(out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / NAME).write_text(render(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent))
