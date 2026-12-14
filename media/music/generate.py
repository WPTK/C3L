"""Generate a LilyPond score for a C3L score.

Usage: python media/music/generate.py SCORE [OUTPUT.ly]
       python media/music/generate.py --example [--check]

The five bands are five pitches and five dynamics, rising from Poor to Excellent.
The score is one whole note at the pitch and dynamic of its band, and the
serialization is its lyric. With --example, writes score-267.ly next to this
file; with --example --check, writes nothing and exits with 1 if the committed
file differs from the generated one.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

PITCHES = ("c'", "d'", "e'", "g'", "a'")  # C major pentatonic, one per band
DYNAMICS = ("\\pp", "\\p", "\\mf", "\\f", "\\ff")
EXAMPLE = 267


def source(score: int) -> str:
    text = c3l.serialize(score)
    name = c3l.band(score)
    index = c3l.BANDS.index(name)
    return (
        '\\version "2.24.0"\n'
        "\\header {\n"
        f'  title = "{text}"\n'
        f'  subtitle = "{name}"\n'
        '  composer = "WPTK"\n'
        '  tagline = ""\n'
        "}\n"
        "\\score {\n"
        "  <<\n"
        "    \\new Voice = \"melody\" {\n"
        "      \\clef treble\n"
        "      \\time 4/4\n"
        f"      {PITCHES[index]}1{DYNAMICS[index]}\n"
        "    }\n"
        "    \\new Lyrics \\lyricsto \"melody\" {\n"
        f'      "{text}"\n'
        "    }\n"
        "  >>\n"
        "  \\layout { }\n"
        "  \\midi { }\n"
        "}\n"
    )


def main(argv: list[str]) -> int:
    if "--example" in argv:
        content = source(EXAMPLE)
        path = HERE / "score-267.ly"
        if "--check" in argv:
            current = path.read_bytes().decode("utf-8") if path.exists() else None
            if current is None or current.replace("\r\n", "\n") != content:
                print("score-267.ly is out of date", file=sys.stderr)
                return 1
            return 0
        path.write_bytes(content.encode("utf-8"))
        return 0
    if not argv:
        raise SystemExit("usage: generate.py SCORE [OUTPUT.ly] | --example [--check]")
    content = source(c3l.parse(f"{argv[0]}/350"))
    if len(argv) > 1:
        Path(argv[1]).write_bytes(content.encode("utf-8"))
    else:
        sys.stdout.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
