# C3L, a 350-point rating scale, in KCL. Maintained by WPTK, MIT license.
# Spec: https://wptk.github.io/C3L/spec/
#
# All arithmetic is integer arithmetic. "Round" is round half up,
# round(a/b) = floor((2a + b) / (2b)). A function that rejects its input
# returns None.
import regex

MIN_SCORE: int = 1
MAX_SCORE: int = 350
SERIALIZED_PATTERN: str = "^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$"
DATE_PATTERN: str = "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"

type Band = "Poor" | "Fair" | "Average" | "Good" | "Excellent"

# Each band and the scores in it, both ends included.
BAND_RANGES = [
    {name = "Poor", min = 1, max = 70}
    {name = "Fair", min = 71, max = 140}
    {name = "Average", min = 141, max = 210}
    {name = "Good", min = 211, max = 280}
    {name = "Excellent", min = 281, max = 350}
]

# True if x is an integer from 1 to 350. Any other value, of any type, is false.
is_valid = lambda x: any -> bool {
    typeof(x) == "int" and MIN_SCORE <= x <= MAX_SCORE
}

# True if text is a serialized score: "N/350" with N from 1 to 350, no whitespace.
is_serialized = lambda text: any -> bool {
    typeof(text) == "str" and regex.match(text, SERIALIZED_PATTERN)
}

# The band of a score, or None if it is not a valid score.
band_of = lambda x: any -> str {
    [r.name for r in BAND_RANGES if is_valid(x) and r.min <= x <= r.max][0] if is_valid(x) else None
}

# "<score>/350", or None if the score is not valid.
serialize = lambda x: any -> str {
    "${x}/${MAX_SCORE}" if is_valid(x) else None
}

# The score in a serialized score, or None if the text is not one.
parse = lambda text: any -> int {
    int(text.split("/")[0]) if is_serialized(text) else None
}

# Round half up: floor((2a + b) / (2b)).
round_half_up = lambda a: int, b: int -> int {
    (2 * a + b) // (2 * b)
}

_sum = lambda xs: [int] -> int {
    sum(xs)
}

# Mean of one or more scores, rounded half up, or None if the input is not a
# non-empty list of valid scores.
aggregate = lambda scores: any -> int {
    round_half_up(_sum(scores), len(scores)) if typeof(scores) == "list" and len(scores) > 0 and all s in scores {
        is_valid(s)
    } else None
}

_pad2 = lambda n: int -> str {
    "0${n}" if n < 10 else "${n}"
}

# 5-star value in half-star steps, one decimal.
half_stars = lambda score: int -> str {
    "${(round_half_up(10 * score, MAX_SCORE) * 5) // 10}.${(round_half_up(10 * score, MAX_SCORE) * 5) % 10}"
}

# 5-star value in quarter-star steps, from 0.25 to 5.00, two decimals.
quarter_stars = lambda score: int -> str {
    "${(min([20, max([1, round_half_up(20 * score, MAX_SCORE)])]) * 25) // 100}.${_pad2((min([20, max([1, round_half_up(20 * score, MAX_SCORE)])]) * 25) % 100)}"
}

# 10-point value, one decimal.
ten_point = lambda score: int -> str {
    "${round_half_up(100 * score, MAX_SCORE) // 10}.${round_half_up(100 * score, MAX_SCORE) % 10}"
}

# 100-point value, a whole number.
hundred_point = lambda score: int -> str {
    "${round_half_up(100 * score, MAX_SCORE)}"
}

# A rated work, matching schema/c3l-record.schema.json. The band and the
# serialized form, when given, have to agree with the score.
schema Record:
    title: str
    score: int
    serialized?: str
    band?: Band
    authors?: [str]
    dates?: [str]
    review?: str

    check:
        len(title) > 0, "title must not be empty"
        is_valid(score), "score must be an integer from 1 to 350"
        serialized == serialize(score) if serialized, "serialized must be the score written as N/350"
        band == band_of(score) if band, "band must be the band of the score"
        len(authors) > 0 if authors, "authors must not be empty"
        len(dates) > 0 if dates, "dates must not be empty"
        all d in dates {
            regex.match(d, DATE_PATTERN)
        } if dates, "each date must be YYYY-MM-DD"
