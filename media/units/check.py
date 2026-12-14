"""Run GNU units on c3l.units and compare with exact unrounded values.

Usage: python media/units/check.py

For every score 1..350 and every unit, `units -f c3l.units` converts the score
to the unit; the result is compared with the exact Fraction from the reference
implementation (c3l.to_scale) to a relative tolerance of 1e-12. The reverse
direction is checked for a sample. Also confirms that units' number is the
unrounded value, not the rounded one, for a score where they differ.
"""

from __future__ import annotations

import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402
from generate import SCALES  # noqa: E402

FILE = str(HERE / "c3l.units")


def convert(expression: str, target: str) -> float:
    run = subprocess.run(
        ["units", "--terse", "--output-format", "%.17g", "-f", FILE, expression, target],
        capture_output=True,
        text=True,
    )
    if run.returncode != 0:
        raise SystemExit(f"units failed on {expression!r} to {target!r}: {run.stderr}{run.stdout}")
    return float(run.stdout.strip())


def close(got: float, want: Fraction) -> bool:
    want_f = float(want)
    return abs(got - want_f) <= 1e-12 * max(1.0, abs(want_f))


def main() -> int:
    problems = []
    for name, maximum in SCALES.items():
        for score in range(1, 351):
            got = convert(f"{score} c3l", name)
            if not close(got, c3l.to_scale(score, maximum)):
                problems.append(f"{score} c3l to {name}: {got}")
        for value in ("0.25", "3.75", "5", "7.6", "76"):
            got = convert(f"{value} {name}", "c3l")
            want = Fraction(value) * Fraction(350, maximum)
            if not close(got, want):
                problems.append(f"{value} {name} to c3l: {got}")
    # Rounding is not expressible: 267 c3l is 3.8142857... stars; the 5-star
    # value rounded to a quarter is 3.75, and units cannot produce that.
    if abs(convert("267 c3l", "c3l_star") - 3.75) < 0.01:
        problems.append("units unexpectedly rounded")
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"units: {len(SCALES) * 350} conversions compared with exact values, {len(problems)} mismatches")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
