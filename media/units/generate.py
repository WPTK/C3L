"""Generate the GNU units definition file for the linear C3L conversions.

Usage: python media/units/generate.py [--check]

Writes c3l.units next to this file. With --check, writes nothing and exits with
1 if the committed file differs from the generated one.

Only the exact linear relations can be written in a units file. Rounding
(half up, the half-star and quarter-star steps, the floor of 1 and the clamp to
0.25) cannot be expressed there, so the numbers units prints are unrounded.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

# unit name -> scale maximum. One c3l is 1/350 of the full scale, so one unit of
# a scale with maximum M is 350/M c3l.
SCALES = {
    "c3l_star": 5,
    "c3l_ten": 10,
    "c3l_hundred": 100,
    "c3l_percent": 100,
}


def per_unit(maximum: int) -> Fraction:
    """c3l in one unit of a scale with this maximum (exact)."""
    return Fraction(c3l.MAX_SCORE, maximum)


def decimal(value: Fraction) -> str:
    text = c3l.to_fixed(value, 6).rstrip("0").rstrip(".")
    if Fraction(text) != value:
        raise ValueError(f"not a short decimal: {value}")
    return text


def units_text() -> str:
    lines = [
        "/ C3L conversions for GNU units. Author: WPTK. License: MIT.",
        "/ Usage: units -f c3l.units '267 c3l' c3l_star",
        "/",
        "/ These are the exact linear relations only. Rounding cannot be written in a",
        "/ units file: the half-star and quarter-star steps, round half up, the floor",
        "/ of 1 on the way in and the 0.25 clamp are not here. The results are unrounded.",
        "/ Results are floating point, so a value such as 2/7 is shown to about 15 digits.",
        "/",
        "c3l !",
    ]
    for name, maximum in SCALES.items():
        lines.append(f"{name:<12} {decimal(per_unit(maximum))} c3l")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    content = units_text()
    path = HERE / "c3l.units"
    if "--check" in argv:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current is None or current.replace("\r\n", "\n") != content:
            print("c3l.units is out of date", file=sys.stderr)
            return 1
        return 0
    path.write_bytes(content.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
