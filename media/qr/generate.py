"""Generate the example QR payloads, and optionally the QR code images.

Usage: python media/qr/generate.py [--check] [--png DIR]

Writes payloads.txt next to this file: one example payload per line. With
--check, writes nothing and exits with 1 if the committed file is out of date.
With --png DIR, also runs qrencode to write one PNG per example into DIR.

The convention: the QR code text is the serialization, "N/350", and nothing
else. No URI scheme, no spaces, no trailing newline.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

EXAMPLES = (1, 267, 350)


def payload(score: int) -> str:
    """The exact text a QR code carries for a score."""
    return c3l.serialize(score)


def qrencode(text: str, out: Path) -> None:
    # -l M: error correction level M. The text is passed as one argument, so no newline is added.
    subprocess.run(["qrencode", "-t", "PNG", "-l", "M", "-s", "8", "-o", str(out), text], check=True)


def main(argv: list[str]) -> int:
    content = "".join(payload(n) + "\n" for n in EXAMPLES)
    path = HERE / "payloads.txt"
    if "--check" in argv:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current is None or current.replace("\r\n", "\n") != content:
            print("payloads.txt is out of date", file=sys.stderr)
            return 1
        return 0
    path.write_bytes(content.encode("utf-8"))
    if "--png" in argv:
        out_dir = Path(argv[argv.index("--png") + 1])
        out_dir.mkdir(parents=True, exist_ok=True)
        for n in EXAMPLES:
            qrencode(payload(n), out_dir / f"c3l-{n}.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
