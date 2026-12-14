"""IBM 80-column punched card, Hollerith code (IBM 029 keypunch assignments).

The text of the card is the serialization followed by its check digit, one
character per column from column 1, the rest of the card blank. A digit is a
single punch in the row of that digit. The slash is two punches in one column,
row 0 and row 1. The card has 12 rows, top to bottom 12, 11, 0, 1 to 9.
"""

from __future__ import annotations

from signals.common import SCORES, DecodeError, frame, parse_xml, unframe

COLUMNS = 80
ROWS = ("12", "11", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9")
HOLE, NO_HOLE = "O", "."

# Card layout in the SVG, in user units.
X0, DX, HOLE_W = 20, 10, 6
Y0, DY, HOLE_H = 30, 14, 9


def punches(ch: str) -> frozenset[str]:
    if ch == "/":
        return frozenset({"0", "1"})
    return frozenset({ch})


def card(score: int) -> list[frozenset[str]]:
    """The 80 columns, each the set of rows punched."""
    cols = [punches(c) for c in frame(score)]
    return cols + [frozenset()] * (COLUMNS - len(cols))


def read_card(cols: list[frozenset[str]]) -> int:
    if len(cols) != COLUMNS:
        raise DecodeError("a card has 80 columns")
    chars = ""
    blank_seen = False
    for punched in cols:
        if not punched:
            blank_seen = True
            continue
        if blank_seen:
            raise DecodeError("punch after a blank column")
        if punched == {"0", "1"}:
            chars += "/"
        elif len(punched) == 1 and next(iter(punched)) in "0123456789":
            chars += next(iter(punched))
        else:
            raise DecodeError(f"column holds an unknown punch combination: {sorted(punched)}")
    return unframe(chars)


def hole_map(score: int) -> str:
    cols = card(score)
    lines = []
    for row in ROWS:
        lines.append(f"{row:>2} " + "".join(HOLE if row in c else NO_HOLE for c in cols))
    return "\n".join(lines) + "\n"


def decode_hole_map(text: str) -> int:
    lines = text.split("\n")
    if len(lines) != len(ROWS) + 1 or lines[-1] != "":
        raise DecodeError("a hole map has 12 lines")
    cols: list[set[str]] = [set() for _ in range(COLUMNS)]
    for row, line in zip(ROWS, lines):
        if len(line) != 3 + COLUMNS or line[:3] != f"{row:>2} ":
            raise DecodeError(f"bad hole map line for row {row}")
        for i, ch in enumerate(line[3:]):
            if ch == HOLE:
                cols[i].add(row)
            elif ch != NO_HOLE:
                raise DecodeError(f"bad character in hole map: {ch!r}")
    return read_card([frozenset(c) for c in cols])


def svg(score: int) -> str:
    cols = card(score)
    width = 2 * X0 + DX * COLUMNS
    height = Y0 + DY * len(ROWS) + 30
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{frame(score)} on an 80-column card, Hollerith code</title>",
        f'<rect x="4" y="4" width="{width - 8}" height="{height - 8}" fill="#fff" stroke="#555" stroke-width="1.5"/>',
    ]
    for r, row in enumerate(ROWS):
        out.append(
            f'<text x="10" y="{Y0 + DY * r + 8}" font-family="Arial, Helvetica, sans-serif" font-size="8" '
            f'fill="#888" text-anchor="middle">{row}</text>'
        )
    for c, punched in enumerate(cols):
        for r, row in enumerate(ROWS):
            if row in punched:
                out.append(
                    f'<rect x="{X0 + DX * c}" y="{Y0 + DY * r}" width="{HOLE_W}" height="{HOLE_H}" fill="#000"/>'
                )
    out.append(
        f'<text x="{width // 2}" y="{height - 14}" font-family="Arial, Helvetica, sans-serif" font-size="12" '
        f'fill="#555" text-anchor="middle">{frame(score)}</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def decode_svg(markup: str) -> int:
    root = parse_xml(markup)
    cols: list[set[str]] = [set() for _ in range(COLUMNS)]
    for r in root.iter("{http://www.w3.org/2000/svg}rect"):
        if r.get("fill") != "#000":
            continue
        cx, rx = divmod(int(r.get("x")) - X0, DX)
        ry, rem = divmod(int(r.get("y")) - Y0, DY)
        if rx or rem or not 0 <= cx < COLUMNS or not 0 <= ry < len(ROWS):
            raise DecodeError("hole at an unknown position")
        if (int(r.get("width")), int(r.get("height"))) != (HOLE_W, HOLE_H):
            raise DecodeError("hole of unknown size")
        if ROWS[ry] in cols[cx]:
            raise DecodeError("two holes at one position")
        cols[cx].add(ROWS[ry])
    return read_card([frozenset(c) for c in cols])


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.txt": hole_map(score), f"{score}.svg": svg(score)}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_hole_map(hole_map(s)) == s
        assert decode_svg(svg(s)) == s
        n += 1
    return n
