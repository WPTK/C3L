"""Five-level punched paper tape, ITA2 (ITU-T Recommendation S.1).

The tape is two blank frames, the figure-shift code, the serialization and its
check digit in the figures case, and two blank frames. A frame is five data
channels and a feed (sprocket) hole. Channel 1 is bit 1, the least significant
bit of the code value in the S.1 table. In the hole map and the drawing the
channels run 1, 2, feed hole, 3, 4, 5, the feed hole sitting between channels
2 and 3 as on 5-level tape.
"""

from __future__ import annotations

from signals.common import SCORES, DecodeError, frame, parse_xml, unframe

BLANK = 0b00000
FIGS = 0b11011
# Figures case of ITA2: the code values of the keys Q W E R T Y U I O P and X.
FIGURES = {
    "1": 0b10111, "2": 0b10011, "3": 0b00001, "4": 0b01010, "5": 0b10000,
    "6": 0b10101, "7": 0b00111, "8": 0b00110, "9": 0b11000, "0": 0b10110,
    "/": 0b11101,
}
_BY_CODE = {v: k for k, v in FIGURES.items()}
LEADER = TRAILER = 2

HOLE, NO_HOLE, FEED = "O", ".", "*"
# Row order of a frame: channels 1, 2, feed, 3, 4, 5.
_ROW_OF_CHANNEL = {1: 0, 2: 1, 3: 3, 4: 4, 5: 5}
FEED_ROW = 2
X0, DX, Y0, DY = 20, 16, 20, 16


def frames(score: int) -> list[int]:
    return [BLANK] * LEADER + [FIGS] + [FIGURES[c] for c in frame(score)] + [BLANK] * TRAILER


def read_frames(codes: list[int]) -> int:
    n = len(codes)
    if n < LEADER + 1 + TRAILER:
        raise DecodeError("tape too short")
    if codes[:LEADER] != [BLANK] * LEADER or codes[-TRAILER:] != [BLANK] * TRAILER:
        raise DecodeError("bad leader or trailer")
    body = codes[LEADER : n - TRAILER]
    if body[0] != FIGS:
        raise DecodeError("tape does not start with the figure shift")
    chars = ""
    for code in body[1:]:
        if code not in _BY_CODE:
            raise DecodeError(f"code {code:05b} is not a figure in the text")
        chars += _BY_CODE[code]
    return unframe(chars)


def _row_bits(code: int) -> list[bool]:
    bits = [bool(code >> (ch - 1) & 1) for ch in (1, 2, 3, 4, 5)]
    return [bits[0], bits[1], True, bits[2], bits[3], bits[4]]  # True: the feed hole


def hole_map(score: int) -> str:
    out = []
    for code in frames(score):
        row = _row_bits(code)
        out.append("".join((FEED if i == FEED_ROW else HOLE) if b else NO_HOLE for i, b in enumerate(row)))
    return "\n".join(out) + "\n"


def _code_from_rows(rows: list[bool]) -> int:
    if not rows[FEED_ROW]:
        raise DecodeError("missing feed hole")
    code = 0
    for ch, r in _ROW_OF_CHANNEL.items():
        if rows[r]:
            code |= 1 << (ch - 1)
    return code


def decode_hole_map(text: str) -> int:
    lines = text.split("\n")
    if lines[-1] != "":
        raise DecodeError("hole map must end with a newline")
    codes = []
    for line in lines[:-1]:
        if len(line) != 6:
            raise DecodeError("a frame has six positions")
        rows = []
        for i, ch in enumerate(line):
            want = FEED if i == FEED_ROW else HOLE
            if ch == want:
                rows.append(True)
            elif ch == NO_HOLE:
                rows.append(False)
            else:
                raise DecodeError(f"bad character in hole map: {ch!r}")
        codes.append(_code_from_rows(rows))
    return read_frames(codes)


def svg(score: int) -> str:
    codes = frames(score)
    width = 2 * X0 + DX * len(codes)
    height = 2 * Y0 + DY * 5 + 24
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{frame(score)} on 5-level paper tape, ITA2 figures</title>",
        f'<rect x="2" y="2" width="{width - 4}" height="{2 * Y0 + DY * 5 - 4}" fill="#fff" stroke="#555" stroke-width="1.5"/>',
    ]
    for i, code in enumerate(codes):
        for r, present in enumerate(_row_bits(code)):
            if present:
                radius = 3 if r == FEED_ROW else 6
                out.append(f'<circle cx="{X0 + DX * i}" cy="{Y0 + DY * r}" r="{radius}" fill="#000"/>')
    out.append(
        f'<text x="{width // 2}" y="{height - 6}" font-family="Arial, Helvetica, sans-serif" font-size="12" '
        f'fill="#555" text-anchor="middle">{frame(score)}</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def decode_svg(markup: str) -> int:
    root = parse_xml(markup)
    grid: dict[int, list[bool]] = {}
    for c in root.iter("{http://www.w3.org/2000/svg}circle"):
        i, rx = divmod(int(c.get("cx")) - X0, DX)
        r, ry = divmod(int(c.get("cy")) - Y0, DY)
        radius = int(c.get("r"))
        if rx or ry or i < 0 or not 0 <= r < 6 or radius != (3 if r == FEED_ROW else 6):
            raise DecodeError("hole at an unknown position or of unknown size")
        rows = grid.setdefault(i, [False] * 6)
        if rows[r]:
            raise DecodeError("two holes at one position")
        rows[r] = True
    count = max(grid) + 1 if grid else 0
    codes = []
    for i in range(count):
        if i not in grid:
            raise DecodeError("frame without a feed hole")
        codes.append(_code_from_rows(grid[i]))
    return read_frames(codes)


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
