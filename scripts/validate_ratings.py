#!/usr/bin/env python3
"""Validate a ratings.csv file that carries C3L ratings.

Standard library plus the c3l package only.

Usage:
    python scripts/validate_ratings.py ratings.csv [--json]

Input
    A UTF-8 CSV file (a leading byte order mark is accepted) whose header
    contains these columns. Other columns may be present and are ignored, and
    the order does not matter:

        Title, Authors, Read Status, Dates Read, Star Rating, Review, C3L Rating

    Fields may be quoted and may contain commas and line breaks. Blank lines
    between records are ignored.

Accepted form of C3L Rating (a documented choice)
    Either a bare integer ("267") or the serialization ("267/350"). Both mean
    the same score. Anything else is reported. Because the serialization has
    a fixed denominator, "N/D" with D other than 350 is reported as a wrong
    denominator. Leading or trailing whitespace, leading zeros, decimals,
    non-numeric text, 0 and values above 350 are each reported.

Star Rating
    Read as a 5-star quarter-star value such as "3.75". When it is present and
    the C3L score is valid, it must equal c3l.quarter_stars(score); otherwise
    the expected value is reported. An empty Star Rating is not compared.

Skipped rows
    A row whose C3L Rating is empty (for example an unread book) is skipped
    and counted, not reported.

Row numbers
    Row 1 is the header. The first record after it is row 2. Row numbers count
    records, not lines, so a multi-line Review field is one row.

Exit status
    0  no problems
    1  at least one problem
    2  the input could not be read (missing file, not UTF-8, wrong header,
       malformed CSV)
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path
from fractions import Fraction

# Run straight from a checkout: the package lives in ../src and is not installed.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import c3l  # noqa: E402

COLUMNS = [
    "Title",
    "Authors",
    "Read Status",
    "Dates Read",
    "Star Rating",
    "Review",
    "C3L Rating",
]

_INTEGER = re.compile(r"-?[0-9]+")
_DECIMAL = re.compile(r"-?[0-9]*\.[0-9]+|-?[0-9]+\.")
_STARS = re.compile(r"[0-9]+(?:\.[0-9]+)?")


class InputError(Exception):
    """The input cannot be read as a ratings file."""


def _problem(row: int, title: str, code: str, message: str) -> dict:
    return {"row": row, "title": title, "code": code, "message": message}


def check_c3l_rating(raw: str, row: int, title: str) -> tuple[int | None, list[dict]]:
    """Check one non-empty C3L Rating cell. Returns (score or None, problems)."""
    problems: list[dict] = []

    def add(code: str, message: str) -> None:
        problems.append(_problem(row, title, code, message))

    text = raw
    if text != text.strip():
        add("whitespace", f"C3L Rating has leading or trailing whitespace: {raw!r}")
        text = text.strip()
    if text == "":
        add("non_numeric", f"C3L Rating is only whitespace: {raw!r}")
        return None, problems

    numerator = text
    if "/" in text:
        if text.count("/") != 1:
            add("non_numeric", f"C3L Rating has more than one '/': {text!r}")
            return None, problems
        numerator, denominator = text.split("/")
        if denominator != str(c3l.MAX_SCORE):
            add(
                "wrong_denominator",
                f"denominator must be exactly {c3l.MAX_SCORE}, found {denominator!r}: {text!r}",
            )
        if numerator != numerator.strip():
            add("whitespace", f"whitespace around the '/' in {text!r}")
            numerator = numerator.strip()

    if _DECIMAL.fullmatch(numerator):
        add("decimal", f"C3L scores are whole numbers, found a decimal: {numerator!r}")
        return None, problems
    if not _INTEGER.fullmatch(numerator):
        add("non_numeric", f"C3L Rating is not a number: {text!r}")
        return None, problems

    digits = numerator.lstrip("-")
    if len(digits) > 1 and digits.startswith("0"):
        add("leading_zeros", f"leading zeros are not allowed: {numerator!r}")
    score = int(numerator)
    if not c3l.is_valid(score):
        add("invalid_score", f"score must be an integer from 1 to 350, found {score}")
        return None, problems
    return score, problems


def check_star_rating(raw: str, score: int, row: int, title: str) -> list[dict]:
    """Compare a Star Rating cell with the quarter-star value of score."""
    text = raw.strip()
    if text == "":
        return []
    if not _STARS.fullmatch(text):
        return [_problem(row, title, "bad_star_rating", f"Star Rating is not a number: {raw!r}")]
    expected = c3l.quarter_stars(score)
    if Fraction(text) != expected:
        return [
            _problem(
                row,
                title,
                "star_mismatch",
                f"Star Rating {text} disagrees with C3L score {score}; expected {c3l.to_fixed(expected, 2)}",
            )
        ]
    return []


def read_rows(path: str) -> list[list[str]]:
    """Read every record of the file, header first. Raises InputError."""
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as error:
        raise InputError(f"cannot read {path}: {error.strerror or error}") from None
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise InputError(f"{path} is not valid UTF-8: {error}") from None
    try:
        return list(csv.reader(io.StringIO(text, newline=""), strict=True))
    except csv.Error as error:
        raise InputError(f"{path} is not valid CSV: {error}") from None


def validate(path: str) -> dict:
    """Validate a file and return the result as a dict. Raises InputError."""
    records = read_rows(path)
    if not records:
        raise InputError(f"{path} is empty")
    header = records[0]
    absent = [name for name in COLUMNS if name not in header]
    repeated = sorted({name for name in COLUMNS if header.count(name) > 1})
    if absent or repeated:
        raise InputError(
            "header must contain each of: " + ", ".join(COLUMNS)
            + ("; missing: " + ", ".join(absent) if absent else "")
            + ("; repeated: " + ", ".join(repeated) if repeated else "")
        )
    title_at, stars_at, rating_at = (
        header.index("Title"), header.index("Star Rating"), header.index("C3L Rating")
    )

    problems: list[dict] = []
    rows = checked = skipped = 0
    for row, fields in enumerate(records[1:], start=2):
        if not fields:
            continue
        rows += 1
        title = fields[title_at] if len(fields) > title_at else ""
        if len(fields) != len(header):
            kind = "missing" if len(fields) < len(header) else "extra"
            problems.append(
                _problem(
                    row,
                    title,
                    "column_count",
                    f"expected {len(header)} columns, found {len(fields)} ({kind} columns)",
                )
            )
            continue
        rating = fields[rating_at]
        if rating == "":
            skipped += 1
            continue
        checked += 1
        score, found = check_c3l_rating(rating, row, title)
        problems.extend(found)
        if score is not None:
            problems.extend(check_star_rating(fields[stars_at], score, row, title))

    return {
        "file": path,
        "rows": rows,
        "checked": checked,
        "skipped": skipped,
        "problems": problems,
        "ok": not problems,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate C3L ratings in a ratings.csv file.")
    parser.add_argument("csv_file", help="path to ratings.csv")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        result = validate(args.csv_file)
    except InputError as error:
        if args.json:
            print(json.dumps({"file": args.csv_file, "error": str(error)}, indent=2))
        else:
            print(f"error: {error}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        for p in result["problems"]:
            print(f"row {p['row']}, {p['title']!r}: {p['message']}")
        print(
            f"{result['checked']} checked, {result['skipped']} skipped (empty C3L Rating), "
            f"{len(result['problems'])} problem(s)"
        )
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
