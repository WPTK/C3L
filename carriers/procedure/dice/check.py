"""Exact proof that the dice procedures are uniform, by enumerating every outcome."""

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import procedures as p  # noqa: E402

failures = 0


def expect(label, got, want):
    global failures
    if got != want:
        print(f"FAIL {label}: got {got!r}, want {want!r}")
        failures += 1


counts = p.dice_counts()
expect("d10 d7 d5: every score exactly once", counts, {s: 1 for s in range(1, 351)})
expect("d5 is the band number",
       all(p.dice_score(a, b, c) and c3l.band(p.dice_score(a, b, c)) == c3l.BANDS[c - 1]
           for a in range(1, 11) for b in range(1, 8) for c in range(1, 6)), True)

counts, rejected = p.d6_counts()
expect("d6: every score exactly 3 times", counts, {s: 3 for s in range(1, 351)})
expect("d6: rejected outcomes", rejected, 6**4 - 1050)
expected = p.expected_d6_dice()
expect("d6: expected dice as a fraction", expected, Fraction(864, 175))
if not Fraction(4) < expected < Fraction(5):
    print("FAIL: expected dice out of range")
    failures += 1
print(f"dice: d10+d7+d5 350 outcomes; d6 method 4 dice, {rejected} of 1296 rejected, "
      f"expected dice {expected} = {float(expected):.4f}, {failures} failures")
sys.exit(1 if failures else 0)
