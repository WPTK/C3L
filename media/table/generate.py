"""Generate the C3L lookup table (CSV) and the serialization regular expression.

Usage: python media/table/generate.py [--check]

Writes c3l-table.csv and c3l-regex.txt next to this file. With --check, writes
nothing and exits with 1 if either committed file differs from the generated one.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

HEADER = "score,serialization,band,half_stars,quarter_stars,ten_point,hundred_point"

# Valid numerators are 1 to 350: 1-9, 10-99, 100-299, 300-349 and 350.
# Plain groups and ranges only, so the same text is valid POSIX ERE and ECMAScript.
REGEX = "^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$"


def table_csv() -> str:
    lines = [HEADER]
    for score in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1):
        lines.append(
            ",".join(
                (
                    str(score),
                    c3l.serialize(score),
                    c3l.band(score),
                    c3l.to_fixed(c3l.half_stars(score), 1),
                    c3l.to_fixed(c3l.quarter_stars(score), 2),
                    c3l.to_fixed(c3l.ten_point(score), 1),
                    str(c3l.hundred_point(score)),
                )
            )
        )
    return "\n".join(lines) + "\n"


def regex_text() -> str:
    return REGEX + "\n"


def outputs() -> dict[str, str]:
    return {"c3l-table.csv": table_csv(), "c3l-regex.txt": regex_text()}


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = False
    for name, text in outputs().items():
        path = HERE / name
        if check:
            current = path.read_bytes().decode("utf-8") if path.exists() else None
            if current is None or current.replace("\r\n", "\n") != text:
                print(f"{name} is out of date", file=sys.stderr)
                stale = True
        else:
            path.write_bytes(text.encode("utf-8"))
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
