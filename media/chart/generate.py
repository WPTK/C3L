"""Generate the printable C3L conversion chart as SVG.

Usage: python media/chart/generate.py [--check]

Writes c3l-chart.svg next to this file. With --check, writes nothing and exits
with 1 if the committed file differs from the generated one. The PDF is made
from the SVG by rsvg-convert (see scripts/build_media.sh) and is not committed.

Geometry: US Letter landscape, 1100 by 850 units. Every ruler maps a value v on
a scale with maximum M to x = 25 + 1050 * v / M, so the four rulers line up.
Score n on the 350 ruler is at x = 25 + 3 * n. All coordinates are exact decimals.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

X0 = 25
WIDTH = 1050
FONT = "Arimo, Arial, Helvetica, sans-serif"
BAND_FILLS = ("#f0f0f0", "#d9d9d9", "#c2c2c2", "#ababab", "#949494")


def x_of(value: Fraction, maximum: int) -> Fraction:
    """x coordinate of a value on a scale with the given maximum."""
    return X0 + Fraction(WIDTH) * Fraction(value) / maximum


def num(value: Fraction) -> str:
    """Format an exact Fraction as a short decimal (denominators here are 1, 2, 4 or 20)."""
    value = Fraction(value)
    text = c3l.to_fixed(value, 3).rstrip("0").rstrip(".")
    if Fraction(text) != value:
        raise ValueError(f"not a short decimal: {value}")
    return text


def line(x: Fraction, y1: int, y2: int, width: str, **attrs: str) -> str:
    extra = "".join(f' {k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<line x1="{num(x)}" y1="{y1}" x2="{num(x)}" y2="{y2}" stroke="#111111" stroke-width="{width}"{extra}/>'


def text(x: Fraction | int, y: int, content: str, size: int = 12, anchor: str = "middle", weight: str = "400") -> str:
    return (
        f'<text x="{num(Fraction(x))}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
        f'font-weight="{weight}" fill="#111111">{content}</text>'
    )


def ruler(title: str, y: int, maximum: int, step: Fraction, label_every: Fraction, label_fmt, name: str) -> list[str]:
    """A baseline at y with ticks pointing up; labels below."""
    out = [f'<g id="ruler-{name}">', text(X0, y - 44, title, 14, "start", "700")]
    out.append(f'<line x1="{X0}" y1="{y}" x2="{X0 + WIDTH}" y2="{y}" stroke="#111111" stroke-width="1"/>')
    k = 0
    while step * k <= maximum:
        value = step * k
        major = (value / label_every).denominator == 1
        out.append(line(x_of(value, maximum), y, y - (16 if major else 8), "1" if major else "0.5", data_value=num(value)))
        if major:
            out.append(text(x_of(value, maximum), y + 16, label_fmt(value), 11))
        k += 1
    out.append("</g>")
    return out


def svg_text() -> str:
    out = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<svg xmlns="http://www.w3.org/2000/svg" width="11in" height="8.5in" viewBox="0 0 1100 850" '
        f'font-family="{FONT}">',
        "<title>C3L conversion chart</title>",
        '<rect width="1100" height="850" fill="#ffffff"/>',
        text(X0, 70, "C3L conversion chart", 40, "start", "700"),
        text(X0, 100, "Score out of 350. Valid scores are the integers 1 to 350. WPTK", 14, "start"),
    ]

    # Band blocks and the 350 ruler.
    out.append('<g id="bands">')
    for index, name in enumerate(c3l.BANDS):
        low, high = c3l.band_range(name)
        x = x_of(Fraction(low - 1), 350)
        out.append(
            f'<rect x="{num(x)}" y="150" width="{num(Fraction(3 * 70))}" height="60" fill="{BAND_FILLS[index]}" '
            f'stroke="#111111" stroke-width="1" data-band="{name}" data-low="{low}" data-high="{high}"/>'
        )
        out.append(text(x + 105, 177, name, 18, "middle", "700"))
        out.append(text(x + 105, 197, f"{low} to {high}", 12))
    out.append("</g>")

    out.append('<g id="ruler-score">')
    out.append(text(X0, 250, "Score, 1 to 350", 14, "start", "700"))
    out.append(f'<line x1="{X0}" y1="290" x2="{X0 + WIDTH}" y2="290" stroke="#111111" stroke-width="1"/>')
    for score in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1):
        x = x_of(Fraction(score), 350)
        if score % 70 == 0:
            height, width = 30, "1.5"
        elif score % 10 == 0:
            height, width = 16, "1"
        elif score % 5 == 0:
            height, width = 10, "0.5"
        else:
            height, width = 6, "0.5"
        out.append(line(x, 290, 290 - height, width, data_score=str(score)))
        if score % 10 == 0:
            out.append(text(x, 306, str(score), 9))
    out.append(text(x_of(Fraction(0), 350), 306, "0", 9))
    out.append("</g>")

    # The other rulers, aligned to the same x range.
    out += ruler("5-star, quarter-star ticks", 400, 5, Fraction(1, 4), Fraction(1, 2), lambda v: num(v), "stars")
    out += ruler("10-point, ticks every 0.1", 510, 10, Fraction(1, 10), Fraction(1), lambda v: num(v), "ten")
    out += ruler("100-point, ticks every 1", 620, 100, Fraction(1), Fraction(10), lambda v: num(v), "hundred")

    # Band edges drawn through every ruler.
    out.append('<g id="band-edges" stroke="#111111" stroke-width="0.75" stroke-dasharray="3 3">')
    for k in range(0, 6):
        x = x_of(Fraction(70 * k), 350)
        out.append(f'<line x1="{num(x)}" y1="150" x2="{num(x)}" y2="632" data-score-edge="{70 * k}"/>')
    out.append("</g>")

    out += [
        text(X0, 700, "Conversions, exact:", 14, "start", "700"),
        text(X0, 724, "stars = score / 70.  10-point = score / 35.  100-point = score x 2 / 7.", 14, "start"),
        text(X0, 748, "Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.", 14, "start"),
        text(X0, 772, "Rounded values: half up. Quarter stars are clamped to 0.25 through 5.00.", 14, "start"),
        text(X0, 820, "Specification: https://wptk.github.io/C3L/spec/", 12, "start"),
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    content = svg_text()
    path = HERE / "c3l-chart.svg"
    if "--check" in argv:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current is None or current.replace("\r\n", "\n") != content:
            print("c3l-chart.svg is out of date", file=sys.stderr)
            return 1
        return 0
    path.write_bytes(content.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
