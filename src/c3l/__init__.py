"""Reference implementation of C3L, the 350-star rating system.

Spec: https://wptk.github.io/C3L/spec/
Source of the scale: https://wptk.org/350.html

All arithmetic is exact (integers and fractions). "Round" always means round
half up; Python's built-in round() rounds half to even and is never used.
"""

from __future__ import annotations

import math
from decimal import Decimal
from fractions import Fraction

__all__ = [
    "BANDS",
    "BAND_WIDTH",
    "C3LError",
    "MAX_SCORE",
    "MIN_SCORE",
    "aggregate",
    "band",
    "band_range",
    "from_scale",
    "half_stars",
    "hundred_point",
    "is_valid",
    "parse",
    "quarter_stars",
    "round_half_up",
    "serialize",
    "ten_point",
    "to_fixed",
    "to_scale",
    "validate",
]

MIN_SCORE = 1
MAX_SCORE = 350
BAND_WIDTH = 70
BANDS = ("Poor", "Fair", "Average", "Good", "Excellent")

_ASCII_DIGITS = "0123456789"


class C3LError(ValueError):
    """Raised for anything that is not a valid C3L score, string or input."""


def _exact(value: object) -> Fraction:
    """Convert a number to an exact Fraction.

    A float is read through its shortest decimal form, so 7.5 means 15/2 and
    0.1 means 1/10.
    """
    if isinstance(value, bool):
        raise C3LError(f"not a number: {value!r}")
    if isinstance(value, (int, Fraction)):
        return Fraction(value)
    try:
        if isinstance(value, float):
            return Fraction(repr(value))
        if isinstance(value, (Decimal, str)):
            return Fraction(value)
    except (ValueError, OverflowError, ZeroDivisionError):
        pass
    raise C3LError(f"not a finite number: {value!r}")


def round_half_up(value: object) -> int:
    """Round to the nearest integer, with exact halves going up."""
    return math.floor(_exact(value) + Fraction(1, 2))


def to_fixed(value: object, places: int) -> str:
    """Format a number with a fixed count of decimals, rounding half up."""
    if places < 0:
        raise C3LError("places must be 0 or more")
    scaled = round_half_up(_exact(value) * 10**places)
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled)).rjust(places + 1, "0")
    if places == 0:
        return sign + digits
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def is_valid(score: object) -> bool:
    """True if score is an integer from 1 to 350."""
    return (
        isinstance(score, int)
        and not isinstance(score, bool)
        and MIN_SCORE <= score <= MAX_SCORE
    )


def validate(score: object) -> int:
    """Return score unchanged if it is a valid C3L score, else raise C3LError."""
    if not is_valid(score):
        raise C3LError(f"not a valid C3L score (integer 1 to 350): {score!r}")
    return score  # type: ignore[return-value]


def band(score: int) -> str:
    """Name of the band a score falls in."""
    return BANDS[math.ceil(Fraction(validate(score), BAND_WIDTH)) - 1]


def band_range(name: str) -> tuple[int, int]:
    """Lowest and highest score of a band, both inclusive."""
    try:
        index = BANDS.index(name)
    except ValueError:
        raise C3LError(f"not a band: {name!r}") from None
    return index * BAND_WIDTH + 1, (index + 1) * BAND_WIDTH


def serialize(score: int) -> str:
    """Serialize a score as "<score>/350"."""
    return f"{validate(score)}/{MAX_SCORE}"


def parse(text: str) -> int:
    """Parse a serialized C3L score. Follows the spec's algorithm step by step."""
    if not isinstance(text, str):
        raise C3LError(f"not a string: {text!r}")
    if text.count("/") != 1:
        raise C3LError(f"expected exactly one '/': {text!r}")
    numerator, denominator = text.split("/")
    if denominator != "350":
        raise C3LError(f"denominator must be exactly '350': {text!r}")
    if numerator == "" or any(c not in _ASCII_DIGITS for c in numerator):
        raise C3LError(f"numerator must be ASCII digits only: {text!r}")
    if numerator[0] == "0":
        raise C3LError(f"numerator must not be 0 or start with 0: {text!r}")
    if len(numerator) > 3:
        raise C3LError(f"numerator is too long: {text!r}")
    value = int(numerator)
    if value > MAX_SCORE:
        raise C3LError(f"numerator is over 350: {text!r}")
    return value


def aggregate(scores) -> int:
    """Mean of one or more scores, rounded half up to a whole C3L score."""
    scores = [validate(s) for s in scores]
    if not scores:
        raise C3LError("cannot aggregate an empty list of scores")
    return round_half_up(Fraction(sum(scores), len(scores)))


def _maximum(maximum: object) -> Fraction:
    m = _exact(maximum)
    if m <= 0:
        raise C3LError(f"scale maximum must be greater than 0: {maximum!r}")
    return m


def to_scale(score: int, maximum: object) -> Fraction:
    """Convert a score to a scale with the given maximum. Exact, not rounded."""
    return Fraction(validate(score), MAX_SCORE) * _maximum(maximum)


def from_scale(value: object, maximum: object) -> int:
    """Convert a value S on a scale with maximum M to a C3L score.

    W = 350 * (S / M), rounded half up, with a floor of 1.
    """
    m = _maximum(maximum)
    s = _exact(value)
    if not 0 <= s <= m:
        raise C3LError(f"value {value!r} is outside 0 to {maximum!r}")
    return max(MIN_SCORE, round_half_up(MAX_SCORE * s / m))


def half_stars(score: int) -> Fraction:
    """5-star value in half-star steps (0, 0.5, ... 5.0)."""
    return Fraction(round_half_up(to_scale(score, 5) * 2), 2)


def quarter_stars(score: int) -> Fraction:
    """5-star value in quarter-star steps, clamped to 0.25 through 5.00."""
    rounded = Fraction(round_half_up(to_scale(score, 5) * 4), 4)
    return min(Fraction(5), max(Fraction(1, 4), rounded))


def ten_point(score: int) -> Fraction:
    """10-point value with one decimal, such as 7.6."""
    return Fraction(round_half_up(to_scale(score, 10) * 10), 10)


def hundred_point(score: int) -> int:
    """100-point value as an integer, such as 76."""
    return round_half_up(to_scale(score, 100))
