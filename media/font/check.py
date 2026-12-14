"""Shape every serialization with HarfBuzz and compare with c3l.quarter_stars.

Usage: python media/font/check.py FONT.ttf

For all 350 "N/350" strings runs hb-shape on the font and compares the output
glyph names with the five-star string expected from c3l.quarter_stars. Also
checks that exactly 20 distinct star strings occur, that plain digits without
a valid serialization are left alone, and that the name table carries the MIT
license text.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402
from build import DIGIT_NAMES, expected_glyphs  # noqa: E402

GLYPH = re.compile(r"([^=|\[\]]+)=\d+(?:\+\d+)?")


def shape(font: Path, text: str) -> list[str]:
    run = subprocess.run(
        ["hb-shape", "--output-format=text", str(font), text],
        capture_output=True,
        text=True,
    )
    if run.returncode != 0:
        raise SystemExit(f"hb-shape failed on {text!r}: {run.stderr}")
    return GLYPH.findall(run.stdout.strip())


def main(font: Path) -> int:
    problems = []
    seen = set()
    for score in range(1, 351):
        got = tuple(shape(font, c3l.serialize(score)))
        want = expected_glyphs(score)
        seen.add(got)
        if got != want:
            problems.append(f"{score}/350: got {got}, expected {want}")
    if len(seen) != 20:
        problems.append(f"{len(seen)} distinct star strings, expected 20")
    # Text that is not a serialization is not replaced.
    for text, names in (("351", ["three", "five", "one"]), ("0/350", ["zero", "slash", "three", "five", "zero"])):
        if shape(font, text) != names:
            problems.append(f"{text!r} was changed: {shape(font, text)}")
    from fontTools.ttLib import TTFont

    names = {r.nameID: r.toUnicode() for r in TTFont(str(font))["name"].names}
    if "MIT" not in names.get(13, "") or "MIT" not in names.get(0, ""):
        problems.append("name table lacks the MIT license text")
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"font: 350 serializations shaped, {len(seen)} distinct star strings, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1])))
