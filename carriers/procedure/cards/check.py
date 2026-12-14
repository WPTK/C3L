"""Exact proof that the card procedure is uniform, by enumerating every outcome."""

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import procedures as p  # noqa: E402

failures = 0


def expect(label, got, want):
    global failures
    if got != want:
        print(f"FAIL {label}: got {got!r}, want {want!r}")
        failures += 1


indexes = sorted(p.card_index(r, s) for r in range(13) for s in range(4))
expect("card index is a bijection onto 0..51", indexes, list(range(52)))
counts, rejected = p.card_counts()
expect("every score exactly 7 times", counts, {s: 7 for s in range(1, 351)})
expect("rejected outcomes", rejected, 52**2 - 2450)
expected = p.expected_cards()
expect("expected cards as a fraction", expected, Fraction(2704, 1225))
print(f"cards: 2704 ordered pairs, {rejected} rejected, expected cards {expected} = {float(expected):.4f}, "
      f"{failures} failures")
sys.exit(1 if failures else 0)
