"""Roman numerals: the score as a fraction over CCCL."""

from __future__ import annotations

import re

from signals.common import SCORES, DecodeError, parse_text

DENOMINATOR = "CCCL"
_VALUES = ((100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
_CANONICAL = re.compile(r"(C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})")


def roman(n: int) -> str:
    """Canonical subtractive Roman numeral for 1 to 399."""
    if not 1 <= n <= 399:
        raise ValueError(n)
    out = ""
    for value, symbol in _VALUES:
        while n >= value:
            out += symbol
            n -= value
    return out


def unroman(s: str) -> int:
    """Strict reader: only canonical subtractive forms, upper case, 1 to 399."""
    if not _CANONICAL.fullmatch(s) or s == "":
        raise DecodeError(f"not a canonical Roman numeral: {s!r}")
    total = 0
    i = 0
    while i < len(s):
        for value, symbol in _VALUES:
            if s.startswith(symbol, i):
                total += value
                i += len(symbol)
                break
    if roman(total) != s:
        raise DecodeError(f"not a canonical Roman numeral: {s!r}")
    return total


def encode(score: int) -> str:
    return f"{roman(score)}/{DENOMINATOR}"


def decode(s: str) -> int:
    if s.count("/") != 1:
        raise DecodeError(f"expected one '/': {s!r}")
    num, den = s.split("/")
    if den != DENOMINATOR:
        raise DecodeError(f"denominator must be exactly {DENOMINATOR}: {s!r}")
    return parse_text(f"{unroman(num)}/350")


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.txt": encode(score) + "\n"}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode(encode(s)) == s
        n += 1
    return n

