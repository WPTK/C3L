"""Check the generated LilyPond sources, and compile a sample with lilypond.

Usage: python media/music/check.py [--no-compile] [--out DIR]

For all 350 scores the generated source is parsed back: its lyric must be the
serialization and parse to the score, and its pitch and dynamic must be those of
the score's band as given by c3l.band. The band boundary scores and 267 are then
compiled with lilypond to PDF and MIDI.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402
from generate import DYNAMICS, PITCHES, source  # noqa: E402

LYRIC = re.compile(r'\\lyricsto "melody" \{\n\s+"([^"]*)"\n')
NOTE = re.compile(r"^\s+([a-g]'+)1(\\[a-z]+)$", re.M)
BOUNDARIES = (1, 70, 71, 140, 141, 210, 211, 267, 280, 281, 350)


def check_source(score: int) -> list[str]:
    src = source(score)
    problems = []
    lyric = LYRIC.search(src)
    note = NOTE.search(src)
    if not lyric or not note:
        return [f"{score}: cannot read lyric or note"]
    if c3l.parse(lyric.group(1)) != score:
        problems.append(f"{score}: lyric {lyric.group(1)!r}")
    index = c3l.BANDS.index(c3l.band(score))
    if (note.group(1), note.group(2)) != (PITCHES[index], DYNAMICS[index]):
        problems.append(f"{score}: note {note.groups()} is not band {index}")
    if f'subtitle = "{c3l.band(score)}"' not in src:
        problems.append(f"{score}: subtitle")
    return problems


def main(argv: list[str]) -> int:
    problems = []
    for score in range(1, 351):
        problems += check_source(score)
    # Five bands give five distinct pitches and five distinct dynamics.
    if len(set(PITCHES)) != 5 or len(set(DYNAMICS)) != 5:
        problems.append("bands do not have distinct pitches and dynamics")
    compiled = 0
    if "--no-compile" not in argv:
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
        with tempfile.TemporaryDirectory() as tmp:
            target = out or Path(tmp)
            target.mkdir(parents=True, exist_ok=True)
            for score in BOUNDARIES:
                ly = target / f"c3l-{score}.ly"
                ly.write_bytes(source(score).encode("utf-8"))
                run = subprocess.run(
                    ["lilypond", "-o", str(target / f"c3l-{score}"), str(ly)],
                    capture_output=True,
                    text=True,
                )
                pdf = target / f"c3l-{score}.pdf"
                if run.returncode != 0 or not pdf.exists() or not pdf.read_bytes().startswith(b"%PDF"):
                    problems.append(f"{score}: lilypond failed\n{run.stderr[-800:]}")
                elif not (target / f"c3l-{score}.midi").exists():
                    problems.append(f"{score}: no midi file")
                else:
                    compiled += 1
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"music: 350 sources checked, {compiled} compiled with lilypond, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
