"""Round trip: encode with qrencode, decode with zbarimg, compare.

Usage: python media/qr/check.py [--all]

Always checks 1/350, 267/350 and 350/350. With --all, checks all 350 scores.
A decoded payload must equal the serialization exactly and parse back to the
same score with c3l.parse.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402
from generate import EXAMPLES, payload, qrencode  # noqa: E402


def decode(png: Path) -> str:
    run = subprocess.run(
        ["zbarimg", "--quiet", "--raw", "-Sdisable", "-Sqrcode.enable", str(png)],
        capture_output=True,
        check=True,
    )
    # --raw prints the text followed by one line feed.
    out = run.stdout.decode("utf-8")
    if not out.endswith("\n"):
        raise SystemExit(f"unexpected zbarimg output: {out!r}")
    return out[:-1]


def main(argv: list[str]) -> int:
    scores = range(1, 351) if "--all" in argv else EXAMPLES
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        for n in scores:
            png = Path(tmp) / f"{n}.png"
            qrencode(payload(n), png)
            got = decode(png)
            if got != c3l.serialize(n) or c3l.parse(got) != n:
                problems.append(f"{n}: decoded {got!r}")
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"qr: {len(list(scores))} scores encoded and decoded, {len(problems)} mismatches")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
