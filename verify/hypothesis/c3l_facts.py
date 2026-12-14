"""C3L integer model and the facts, as plain Python over integers.

Independent of the reference implementation in src/c3l. Round half up of a / b
is floor((2a + b) / (2b)). No floats, no Fractions.
"""

MIN_SCORE = 1
MAX_SCORE = 350
SCORES = range(MIN_SCORE, MAX_SCORE + 1)

# Rounded display variants as (k, b): the value is round_half_up(k * W / b).
VARIANTS = {
    "half-star": (2, 70),
    "quarter-star": (4, 70),
    "10-point": (10, 35),
    "100-point": (2, 7),
}

# Scores whose quarter-star round trip changes band.
CHANGE_SET = tuple(w for start in (71, 141, 211, 281) for w in range(start, start + 8))


def rdiv(a, b):
    """Round half up of a / b for a >= 0, b > 0."""
    return (2 * a + b) // (2 * b)


def is_valid(w):
    return isinstance(w, int) and not isinstance(w, bool) and 1 <= w <= 350


def band(w):
    """Band number 1..5 of a score: ceil(W / 70)."""
    return (w + 69) // 70


def band_bounds(b):
    return 70 * (b - 1) + 1, 70 * b


def q_raw(w):
    return rdiv(4 * w, 70)


def q(w):
    return min(20, max(1, q_raw(w)))


def back(units):
    return max(1, rdiv(350 * units, 20))


def round_trip(w):
    return back(q(w))


def from_scale(s, m):
    return max(1, rdiv(350 * s, m))


def serialize(w):
    return f"{w}/350"


def parse(text):
    """Return the score for a serialized string, or None if it is not one."""
    if not isinstance(text, str) or text.count("/") != 1:
        return None
    numerator, denominator = text.split("/")
    if denominator != "350":
        return None
    if numerator == "" or any(c not in "0123456789" for c in numerator):
        return None
    if numerator[0] == "0" or len(numerator) > 3:
        return None
    value = int(numerator)
    return value if value <= 350 else None


def mean(scores):
    return rdiv(sum(scores), len(scores))


def lands_on_half(k, b, w):
    """True if k * W / b is exactly n + 1/2 for an integer n."""
    return (2 * k * w) % (2 * b) == b


# Each fact takes one score (or one argument tuple) and returns True when it holds.

def fact_one_band(w):
    inside = [b for b in range(1, 6) if band_bounds(b)[0] <= w <= band_bounds(b)[1]]
    return inside == [band(w)]


def fact_boundaries():
    pairs = [(1, 1), (70, 1), (71, 2), (140, 2), (141, 3), (210, 3), (211, 4), (280, 4), (281, 5), (350, 5)]
    return all(band(w) == b for w, b in pairs) and not is_valid(0) and not is_valid(351)


def fact_parse_serialize(w):
    return parse(serialize(w)) == w


def fact_mean_valid(scores):
    return is_valid(mean(scores))


def fact_from_scale_valid(s, m):
    return is_valid(from_scale(s, m))


def fact_no_half(w):
    return not any(lands_on_half(k, b, w) for k, b in VARIANTS.values())


def fact_clamp(w):
    changed = q(w) != q_raw(w)
    return changed == (w <= 8) and 1 <= q(w) <= 20 and q_raw(w) <= 20


def fact_round_trip_valid(w):
    return is_valid(round_trip(w))


def fact_band_change(w):
    changed = band(round_trip(w)) != band(w)
    if changed != (w in CHANGE_SET):
        return False
    return (not changed) or band(round_trip(w)) == band(w) - 1
