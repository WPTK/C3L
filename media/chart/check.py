"""Check tick positions in the chart SVG by parsing it.

Usage: python media/chart/check.py [SVG_FILE]

Every tick must sit at x = 25 + 1050 * value / maximum, with exact arithmetic,
on all four rulers; the five band blocks must start and end at the band edges.
"""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"


def main(path: Path) -> int:
    root = ET.parse(path).getroot()
    problems: list[str] = []

    def x_of(value: Fraction, maximum: int) -> Fraction:
        return 25 + Fraction(1050) * value / maximum

    def group(ident: str) -> ET.Element:
        for g in root.iter(f"{NS}g"):
            if g.get("id") == ident:
                return g
        raise SystemExit(f"missing group {ident}")

    ticks = [ln for ln in group("ruler-score").iter(f"{NS}line") if ln.get("data-score")]
    if sorted(int(t.get("data-score")) for t in ticks) != list(range(1, 351)):
        problems.append("score ruler does not have exactly one tick per score 1..350")
    for t in ticks:
        n = int(t.get("data-score"))
        if Fraction(t.get("x1")) != x_of(Fraction(n), 350) or t.get("x1") != t.get("x2"):
            problems.append(f"score tick {n} at x={t.get('x1')}")

    for name, maximum, count in (("stars", 5, 21), ("ten", 10, 101), ("hundred", 100, 101)):
        found = [ln for ln in group(f"ruler-{name}").iter(f"{NS}line") if ln.get("data-value")]
        if len(found) != count:
            problems.append(f"ruler {name}: {len(found)} ticks, expected {count}")
        for t in found:
            value = Fraction(t.get("data-value"))
            if Fraction(t.get("x1")) != x_of(value, maximum):
                problems.append(f"ruler {name} value {value} at x={t.get('x1')}")

    rects = [r for r in group("bands").iter(f"{NS}rect")]
    if [r.get("data-band") for r in rects] != list(c3l.BANDS):
        problems.append("band blocks are not the five bands in order")
    for r in rects:
        low, high = c3l.band_range(r.get("data-band"))
        left = Fraction(r.get("x"))
        right = left + Fraction(r.get("width"))
        if (left, right) != (x_of(Fraction(low - 1), 350), x_of(Fraction(high), 350)):
            problems.append(f"band {r.get('data-band')} spans {left} to {right}")
        if (int(r.get("data-low")), int(r.get("data-high"))) != (low, high):
            problems.append(f"band {r.get('data-band')} has wrong data attributes")

    # Alignment: the same fraction of the scale gives the same x on every ruler.
    for k in range(0, 6):
        edge = x_of(Fraction(70 * k), 350)
        if edge != x_of(Fraction(k), 5) or edge != x_of(Fraction(2 * k), 10) or edge != x_of(Fraction(20 * k), 100):
            problems.append(f"band edge {k} not aligned across scales")

    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"chart: {len(ticks)} score ticks and 3 other rulers checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "c3l-chart.svg"))
