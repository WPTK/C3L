"""Shared helpers: the serialization, the check digit and the command line."""

from __future__ import annotations

import sys
from pathlib import Path

import signals  # noqa: F401  (puts src/ on the path)
import c3l

SCORES = range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1)
EXAMPLE_SCORE = 267


class DecodeError(ValueError):
    """An artifact that does not decode to exactly one valid C3L score."""


def text(score: int) -> str:
    """The serialization, for example "267/350"."""
    return c3l.serialize(score)


def check_digit(serialization: str) -> str:
    """Sum of the decimal digits of the serialization, modulo 10.

    A single changed digit changes the sum by 1 to 9, so the check digit
    always detects it. A single change that turns a digit into the slash,
    or the slash into a digit, is caught by the strict parser.
    """
    return str(sum(int(c) for c in serialization if c in "0123456789") % 10)


def frame(score: int) -> str:
    """The serialization followed by its check digit, for example "267/3503"."""
    s = text(score)
    return s + check_digit(s)


def unframe(framed: str) -> int:
    """Verify the check digit, then parse the serialization with c3l.parse."""
    if len(framed) < 2 or framed[-1] not in "0123456789":
        raise DecodeError(f"missing check digit: {framed!r}")
    body, check = framed[:-1], framed[-1]
    score = parse_text(body)
    if check_digit(body) != check:
        raise DecodeError(f"check digit mismatch: {framed!r}")
    return score


def parse_text(serialization: str) -> int:
    try:
        return c3l.parse(serialization)
    except c3l.C3LError as exc:
        raise DecodeError(str(exc)) from None


def parse_xml(markup: str):
    """Parse an SVG or XML artifact. Documents with a DOCTYPE or entities are refused."""
    import xml.etree.ElementTree as ET

    if "<!" in markup.replace("<!--", ""):
        raise DecodeError("DOCTYPE and entity declarations are not accepted")
    try:
        return ET.fromstring(markup)
    except ET.ParseError as exc:
        raise DecodeError(f"not well-formed XML: {exc}") from None


def write_all(directory, files) -> None:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        data = content.encode("utf-8") if isinstance(content, str) else content
        (directory / name).write_bytes(data)  # bytes: LF endings, no translation


def run_cli(name: str, module) -> None:
    """Command line shared by every item.

    python -m signals.<item> emit DIR     write every artifact for score 267
    python -m signals.<item> example DIR  write the text artifacts for score 267
    python -m signals.<item> verify       round-trip all 350 scores
    """
    args = sys.argv[1:]
    usage = run_cli.__doc__
    if not args:
        raise SystemExit(usage)
    cmd = args[0]
    if cmd == "emit" and len(args) == 2:
        write_all(args[1], {**module.text_artifacts(EXAMPLE_SCORE), **module.binary_artifacts(EXAMPLE_SCORE)})
    elif cmd == "example" and len(args) == 2:
        write_all(args[1], module.text_artifacts(EXAMPLE_SCORE))
    elif cmd == "verify" and len(args) == 1:
        done = module.verify()
        if done != len(SCORES):
            raise SystemExit(f"{name}: only {done} of {len(SCORES)} scores round-tripped")
        print(f"{name}: {done}/{len(SCORES)} scores round-trip exactly")
    else:
        raise SystemExit(usage)
