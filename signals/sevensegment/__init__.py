"""Seven-segment display and 5x7 dot-matrix encodings.

The display shows the serialization and its check digit, one character per
cell. Segments are named a (top), b (upper right), c (lower right), d (bottom),
e (lower left), f (upper left), g (middle). The display has no slash, so this
encoding defines one: the slash is segments b, g and e, the diagonal from upper
right to lower left. The 6 and 9 are drawn with their tails (segments a and d).
"""

from __future__ import annotations

from signals.common import SCORES, DecodeError, frame, parse_xml, unframe

SEGMENTS = "abcdefg"
PATTERNS = {
    "0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg",
    "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg",
    "/": "beg",
}
_BITS = {ch: "".join("1" if s in segs else "0" for s in SEGMENTS) for ch, segs in PATTERNS.items()}
_BY_BITS = {v: k for k, v in _BITS.items()}

# 5x7 dot-matrix glyphs, seven rows of five dots, "#" lit.
GLYPHS = {
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    "/": (".....", "....#", "...#.", "..#..", ".#...", "#....", "....."),
}
_BY_GLYPH = {g: ch for ch, g in GLYPHS.items()}

LIT, OFF = "#000", "#e6e6e6"
PITCH = 56


def bit_table(score: int) -> str:
    return "".join(_BITS[c] + "\n" for c in frame(score))


def decode_bit_table(text: str) -> int:
    lines = text.split("\n")
    if lines[-1] != "":
        raise DecodeError("bit table must end with a newline")
    chars = ""
    for line in lines[:-1]:
        if line not in _BY_BITS:
            raise DecodeError(f"not a segment pattern: {line!r}")
        chars += _BY_BITS[line]
    return unframe(chars)


def dot_matrix(score: int) -> str:
    cells = [GLYPHS[c] for c in frame(score)]
    return "\n".join(" ".join(cell[r] for cell in cells) for r in range(7)) + "\n"


def decode_dot_matrix(text: str) -> int:
    lines = text.split("\n")
    if len(lines) != 8 or lines[-1] != "":
        raise DecodeError("a dot-matrix text has seven lines")
    rows = [line.split(" ") for line in lines[:7]]
    count = len(rows[0])
    if any(len(r) != count for r in rows):
        raise DecodeError("rows of different length")
    chars = ""
    for i in range(count):
        glyph = tuple(rows[r][i] for r in range(7))
        if glyph not in _BY_GLYPH:
            raise DecodeError("not a glyph")
        chars += _BY_GLYPH[glyph]
    return unframe(chars)


def _hex(x1, y1, x2, y2, t=3):
    """A hexagonal segment along the line from (x1, y1) to (x2, y2)."""
    if y1 == y2:
        pts = [(x1, y1), (x1 + t, y1 - t), (x2 - t, y1 - t), (x2, y1), (x2 - t, y1 + t), (x1 + t, y1 + t)]
    else:
        pts = [(x1, y1), (x1 + t, y1 + t), (x1 + t, y2 - t), (x1, y2), (x1 - t, y2 - t), (x1 - t, y1 + t)]
    return " ".join(f"{x},{y}" for x, y in pts)


_SEG_SHAPES = {
    "a": (6, 6, 34, 6), "b": (36, 8, 36, 33), "c": (36, 37, 36, 62), "d": (6, 64, 34, 64),
    "e": (4, 37, 4, 62), "f": (4, 8, 4, 33), "g": (6, 35, 34, 35),
}


def svg(score: int) -> str:
    chars = frame(score)
    width, height = 20 + PITCH * len(chars), 110
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{chars} on a seven-segment display</title>",
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
    ]
    for i, ch in enumerate(chars):
        out.append(f'<g transform="translate({10 + PITCH * i},10)">')
        for seg in SEGMENTS:
            fill = LIT if seg in PATTERNS[ch] else OFF
            out.append(f'<polygon id="{seg}" points="{_hex(*_SEG_SHAPES[seg])}" fill="{fill}"/>')
        out.append("</g>")
    out.append(
        f'<text x="{width // 2}" y="100" font-family="Arial, Helvetica, sans-serif" font-size="12" '
        f'fill="#555" text-anchor="middle">{chars}</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def decode_svg(markup: str) -> int:
    root = parse_xml(markup)
    chars = ""
    groups = [g for g in root.iter("{http://www.w3.org/2000/svg}g")]
    if not groups:
        raise DecodeError("no cells")
    for g in groups:
        polys = g.findall("{http://www.w3.org/2000/svg}polygon")
        if [p.get("id") for p in polys] != list(SEGMENTS):
            raise DecodeError("a cell needs the seven segments in order")
        bits = ""
        for p in polys:
            if p.get("fill") not in (LIT, OFF):
                raise DecodeError("unknown segment fill")
            bits += "1" if p.get("fill") == LIT else "0"
        if bits not in _BY_BITS:
            raise DecodeError("not a segment pattern")
        chars += _BY_BITS[bits]
    return unframe(chars)


def matrix_svg(score: int) -> str:
    chars = frame(score)
    pitch, step = 8 * 12, 12
    width, height = 20 + pitch * len(chars), 8 * 12 + 40
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f"<title>{chars} on a 5x7 dot-matrix display</title>",
        f'<rect width="{width}" height="{height}" fill="#fff"/>',
    ]
    for i, ch in enumerate(chars):
        out.append(f'<g transform="translate({16 + pitch * i},16)">')
        for r, row in enumerate(GLYPHS[ch]):
            for c, dot in enumerate(row):
                fill = LIT if dot == "#" else OFF
                out.append(f'<circle cx="{c * step}" cy="{r * step}" r="4" fill="{fill}"/>')
        out.append("</g>")
    out.append(
        f'<text x="{width // 2}" y="{height - 12}" font-family="Arial, Helvetica, sans-serif" font-size="12" '
        f'fill="#555" text-anchor="middle">{chars}</text>'
    )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def decode_matrix_svg(markup: str) -> int:
    root = parse_xml(markup)
    chars = ""
    groups = [g for g in root.iter("{http://www.w3.org/2000/svg}g")]
    if not groups:
        raise DecodeError("no cells")
    for g in groups:
        dots = g.findall("{http://www.w3.org/2000/svg}circle")
        if len(dots) != 35:
            raise DecodeError("a cell needs 35 dots")
        rows = []
        for r in range(7):
            row = ""
            for c in range(5):
                d = dots[r * 5 + c]
                if (int(d.get("cx")), int(d.get("cy"))) != (c * 12, r * 12) or d.get("fill") not in (LIT, OFF):
                    raise DecodeError("dot out of place")
                row += "#" if d.get("fill") == LIT else "."
            rows.append(row)
        if tuple(rows) not in _BY_GLYPH:
            raise DecodeError("not a glyph")
        chars += _BY_GLYPH[tuple(rows)]
    return unframe(chars)


def text_artifacts(score: int) -> dict[str, str]:
    return {
        f"{score}.bits.txt": bit_table(score),
        f"{score}.dots.txt": dot_matrix(score),
        f"{score}.svg": svg(score),
        f"{score}.dots.svg": matrix_svg(score),
    }


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_bit_table(bit_table(s)) == s
        assert decode_dot_matrix(dot_matrix(s)) == s
        assert decode_svg(svg(s)) == s
        assert decode_matrix_svg(matrix_svg(s)) == s
        n += 1
    return n
