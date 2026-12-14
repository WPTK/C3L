"""Flag semaphore positions and International Code of Signals numeral pennants.

Semaphore. Each arm points in one of eight directions, numbered 0 to 7 in 45
degree steps starting at straight down and turning clockwise as the viewer sees
the signaller: 0 down, 1 lower left, 2 left, 3 upper left, 4 up, 5 upper right,
6 right, 7 lower right. A position is the pair of directions of the two arms.
The digits use the semaphore letters A to I and K: 1 to 9 are A to I, 0 is K.
The numerals sign (the pair 3 and 7) comes first. The slash has no semaphore
sign; it is sent as the rest position, both arms down, which also separates
numbers. The check digit is the last digit.

Pennants. The ten numeral pennants 0 to 9 of the International Code of Signals
send the digits, with the code and answering pennant as the separator in place
of the slash. The pennants are drawn in outline and labelled; no colour is used.
"""

from __future__ import annotations

import math

from signals.common import SCORES, DecodeError, frame, unframe

NUMERALS = (3, 7)
REST = (0, 0)
POSITIONS = {
    "1": (0, 1), "2": (0, 2), "3": (0, 3), "4": (0, 4), "5": (0, 5), "6": (0, 6), "7": (0, 7),
    "8": (1, 2), "9": (1, 3), "0": (1, 4),
}
_BY_PAIR = {v: k for k, v in POSITIONS.items()}
_BY_PAIR[REST] = "/"


def signs(score: int) -> list[tuple[str, tuple[int, int]]]:
    out = [("numerals", NUMERALS)]
    for c in frame(score):
        out.append(("rest", REST) if c == "/" else (c, POSITIONS[c]))
    return out


def position_list(score: int) -> str:
    return "".join(f"{label} {a} {b}\n" for label, (a, b) in signs(score))


def decode_position_list(text: str) -> int:
    lines = text.split("\n")
    if lines[-1] != "" or len(lines) < 3:
        raise DecodeError("position list must end with a newline")
    pairs = []
    for line in lines[:-1]:
        parts = line.split(" ")
        if len(parts) != 3 or not all(p in "01234567" and len(p) == 1 for p in parts[1:]):
            raise DecodeError(f"bad position line: {line!r}")
        pairs.append((parts[0], (int(parts[1]), int(parts[2]))))
    return _read(pairs)


def _read(pairs) -> int:
    if pairs[0][1] != NUMERALS or pairs[0][0] != "numerals":
        raise DecodeError("must start with the numerals sign")
    chars = ""
    for label, pair in pairs[1:]:
        if pair not in _BY_PAIR:
            raise DecodeError(f"position {pair} is not a digit or the rest position")
        ch = _BY_PAIR[pair]
        if label != ("rest" if ch == "/" else ch):
            raise DecodeError(f"label {label!r} does not match position {pair}")
        chars += ch
    return unframe(chars)


# ---- drawing ---------------------------------------------------------------
CELL_W, CELL_H = 120, 160
SHOULDER = {"R": (48, 52), "L": (72, 52)}  # viewer's left and right
ARM, FLAG = 40, 20


def _direction(index: int) -> tuple[float, float]:
    t = math.radians(45 * index)
    return -math.sin(t), math.cos(t)  # x to the viewer's left, y down


def _f(x: float) -> str:
    return f"{x:.1f}"


def semaphore_svg(score: int) -> str:
    items = signs(score)
    width, height = CELL_W * len(items), CELL_H + 30
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{frame(score)} in flag semaphore</title>",
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
    ]
    for i, (label, (a, b)) in enumerate(items):
        out.append(f'<g id="frame-{i}" transform="translate({CELL_W * i},0)">')
        out.append('<circle cx="60" cy="24" r="10" fill="#fff" stroke="#000" stroke-width="2"/>')
        out.append('<line x1="60" y1="34" x2="60" y2="100" stroke="#000" stroke-width="3"/>')
        out.append('<line x1="60" y1="100" x2="48" y2="148" stroke="#000" stroke-width="3"/>')
        out.append('<line x1="60" y1="100" x2="72" y2="148" stroke="#000" stroke-width="3"/>')
        out.append('<line x1="48" y1="52" x2="72" y2="52" stroke="#000" stroke-width="3"/>')
        # The larger direction is drawn from the viewer's left shoulder.
        for side, index in (("R", min(a, b)), ("L", max(a, b))):
            sx, sy = SHOULDER[side]
            dx, dy = _direction(index)
            ex, ey = sx + ARM * dx, sy + ARM * dy
            px, py = -dy, dx  # perpendicular
            fx, fy = ex + FLAG * dx, ey + FLAG * dy
            out.append(f'<line x1="{sx}" y1="{sy}" x2="{_f(ex)}" y2="{_f(ey)}" stroke="#000" stroke-width="2"/>')
            quad = [(ex, ey), (fx, fy), (fx + FLAG * px, fy + FLAG * py), (ex + FLAG * px, ey + FLAG * py)]
            pts = " ".join(f"{_f(x)},{_f(y)}" for x, y in quad)
            out.append(f'<polygon points="{pts}" fill="#d9d9d9" stroke="#000" stroke-width="1.5"/>')
        out.append(
            f'<text x="60" y="{CELL_H + 18}" font-family="Arial, Helvetica, sans-serif" font-size="12" '
            f'fill="#333" text-anchor="middle">{label} ({a},{b})</text>'
        )
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---- International Code of Signals numeral pennants ------------------------
PENNANT_NAMES = {
    "0": "ZERO", "1": "ONE", "2": "TWO", "3": "THREE", "4": "FOUR",
    "5": "FIVE", "6": "SIX", "7": "SEVEN", "8": "EIGHT", "9": "NINE",
}
CODE = "code"


def pennants(score: int) -> list[str]:
    return [CODE if c == "/" else c for c in frame(score)]


def pennant_list(score: int) -> str:
    return "".join(f"{p}\n" for p in pennants(score))


def decode_pennant_list(text: str) -> int:
    lines = text.split("\n")
    if lines[-1] != "":
        raise DecodeError("pennant list must end with a newline")
    chars = ""
    for line in lines[:-1]:
        if line == CODE:
            chars += "/"
        elif line in PENNANT_NAMES:
            chars += line
        else:
            raise DecodeError(f"not a numeral pennant: {line!r}")
    return unframe(chars)


def pennant_svg(score: int) -> str:
    items = pennants(score)
    cw = 150
    width, height = cw * len(items), 110
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{frame(score)} in International Code of Signals numeral pennants</title>",
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
    ]
    for i, p in enumerate(items):
        name = "CODE AND ANSWERING" if p == CODE else f"NUMERAL {PENNANT_NAMES[p]}"
        out.append(f'<g id="pennant-{i}" transform="translate({cw * i},0)">')
        out.append('<line x1="10" y1="10" x2="10" y2="90" stroke="#000" stroke-width="3"/>')
        if p == CODE:  # the code and answering pennant has a truncated tip
            out.append('<polygon points="10,25 120,37 120,53 10,65" fill="#fff" stroke="#000" stroke-width="2"/>')
        else:
            out.append('<polygon points="10,25 135,45 10,65" fill="#d9d9d9" stroke="#000" stroke-width="2"/>')
        out.append(
            f'<text x="42" y="51" font-family="Arial, Helvetica, sans-serif" font-size="18" fill="#000">'
            f'{"C" if p == CODE else p}</text>'
        )
        out.append(
            f'<text x="75" y="95" font-family="Arial, Helvetica, sans-serif" font-size="9" fill="#333" '
            f'text-anchor="middle">{name}</text>'
        )
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def text_artifacts(score: int) -> dict[str, str]:
    return {
        f"{score}.semaphore.txt": position_list(score),
        f"{score}.semaphore.svg": semaphore_svg(score),
        f"{score}.pennants.txt": pennant_list(score),
        f"{score}.pennants.svg": pennant_svg(score),
    }


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_position_list(position_list(s)) == s
        assert decode_pennant_list(pennant_list(s)) == s
        n += 1
    return n
