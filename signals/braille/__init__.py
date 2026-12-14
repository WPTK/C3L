"""Unified English Braille: numbers and the slash as braille cells.

The text is the serialization followed by its check digit. A run of digits is
written as the numeric indicator (dots 3456) and then one cell per digit; the
slash is dots 456 followed by dots 34, after which the numeric indicator is
written again. The cells are also drawn as an SVG with one circle per dot
position: a filled circle is a raised dot, an open one is flat.
"""

from __future__ import annotations

from signals.common import SCORES, DecodeError, frame, parse_xml, unframe

NUMERIC = 0x3C  # dots 3456
SLASH = (0x38, 0x0C)  # dots 456, then dots 34
# Dot masks: dot 1 = 1, dot 2 = 2, dot 3 = 4, dot 4 = 8, dot 5 = 16, dot 6 = 32.
# Digits 1 to 9 and 0 are the cells of a to j.
DIGITS = {"1": 0x01, "2": 0x03, "3": 0x09, "4": 0x19, "5": 0x11, "6": 0x0B, "7": 0x1B, "8": 0x13, "9": 0x0A, "0": 0x1A}
_BY_MASK = {mask: d for d, mask in DIGITS.items()}

PITCH = 36  # horizontal distance between cells
MARGIN = 20
COL = (0, 14)  # dot columns: dots 1 to 3, dots 4 to 6
ROW = (20, 34, 48)
_DOT_POS = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 0), 5: (1, 1), 6: (1, 2)}  # dot -> (column, row)


def cells(framed: str) -> list[int]:
    out: list[int] = []
    numeric = False
    for ch in framed:
        if ch == "/":
            out.extend(SLASH)
            numeric = False
        else:
            if not numeric:
                out.append(NUMERIC)
                numeric = True
            out.append(DIGITS[ch])
    return out


def from_cells(masks: list[int]) -> str:
    out = ""
    numeric = False
    i = 0
    while i < len(masks):
        m = masks[i]
        if m == NUMERIC:
            if numeric:
                raise DecodeError("numeric indicator inside a number")
            numeric = True
            i += 1
            if i == len(masks) or masks[i] not in _BY_MASK:
                raise DecodeError("numeric indicator not followed by a digit")
        elif tuple(masks[i : i + 2]) == SLASH:
            out += "/"
            numeric = False
            i += 2
        elif numeric and m in _BY_MASK:
            out += _BY_MASK[m]
            i += 1
        else:
            raise DecodeError(f"unexpected cell {m:#04x}")
    return out


def encode(score: int) -> str:
    return "".join(chr(0x2800 + m) for m in cells(frame(score)))


def decode(s: str) -> int:
    if not all(0x2800 <= ord(c) <= 0x28FF for c in s):
        raise DecodeError("not a braille pattern")
    return unframe(from_cells([ord(c) - 0x2800 for c in s]))


def svg(score: int) -> str:
    masks = cells(frame(score))
    width = 2 * MARGIN + PITCH * len(masks)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="100" viewBox="0 0 {width} 100">',
        f"<title>{frame(score)} in Unified English Braille</title>",
        f'<rect width="{width}" height="100" fill="#fff"/>',
    ]
    for i, mask in enumerate(masks):
        for dot in range(1, 7):
            col, row = _DOT_POS[dot]
            x = MARGIN + PITCH * i + COL[col]
            y = ROW[row]
            if mask >> (dot - 1) & 1:
                lines.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#000"/>')
            else:
                lines.append(f'<circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="#999" stroke-width="1"/>')
    lines.append(
        f'<text x="{width // 2}" y="90" font-family="Arial, Helvetica, sans-serif" font-size="12" fill="#555" '
        f'text-anchor="middle">{frame(score)}</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def decode_svg(markup: str) -> int:
    root = parse_xml(markup)
    ns = "{http://www.w3.org/2000/svg}"
    dots: dict[tuple[int, int, int], int] = {}
    for c in root.iter(ns + "circle"):
        x, y = int(c.get("cx")) - MARGIN, int(c.get("cy"))
        cell, col_x = divmod(x, PITCH)
        if col_x not in COL or y not in ROW or x < 0:
            raise DecodeError("dot at an unknown position")
        key = (cell, COL.index(col_x), ROW.index(y))
        if key in dots:
            raise DecodeError("two dots at one position")
        fill = c.get("fill")
        if fill not in ("#000", "#fff"):
            raise DecodeError("unknown dot fill")
        dots[key] = fill == "#000"
    if not dots:
        raise DecodeError("no dots")
    count = max(k[0] for k in dots) + 1
    masks = []
    for cell in range(count):
        mask = 0
        for dot, (col, row) in _DOT_POS.items():
            if (cell, col, row) not in dots:
                raise DecodeError("missing dot position")
            if dots[(cell, col, row)]:
                mask |= 1 << (dot - 1)
        masks.append(mask)
    if len(dots) != 6 * count:
        raise DecodeError("extra dots")
    return unframe(from_cells(masks))


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.txt": encode(score) + "\n", f"{score}.svg": svg(score)}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode(encode(s)) == s
        assert decode_svg(svg(s)) == s
        n += 1
    return n
