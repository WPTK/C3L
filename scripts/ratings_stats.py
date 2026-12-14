#!/usr/bin/env python3
"""Compute summary statistics for a ratings CSV and write them as JSON.

Usage:
    python scripts/ratings_stats.py RATINGS.csv [--sample] [--output paper/stats.json]

The CSV needs exactly these columns:
    Title, Authors, Read Status, Dates Read, Star Rating, Review, C3L Rating

A row counts as rated when "C3L Rating" holds a valid C3L score, written as
"267" or "267/350". An empty "C3L Rating" is an unrated row and is skipped; any
other value is an error. "Star Rating" is compared with the quarter-star value
that the C3L reference implementation gives for the score.

The JSON records "source": "sample" when --sample is given and "ratings"
otherwise, so a document that shows the numbers can say where they came from.
All arithmetic is exact (integers and fractions) and the output has no
timestamps, so the same CSV always gives the same file.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

try:
    import c3l
except ImportError:  # run from a checkout without installing the package
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
    import c3l

COLUMNS = [
    "Title",
    "Authors",
    "Read Status",
    "Dates Read",
    "Star Rating",
    "Review",
    "C3L Rating",
]
BIN_WIDTH = 10
BIN_COUNT = c3l.MAX_SCORE // BIN_WIDTH  # 35


def read_scores(path: Path) -> tuple[int, list[int], list[tuple[int, Fraction | None]]]:
    """Return (row count, scores, [(score, star rating or None), ...])."""
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        absent = [name for name in COLUMNS if name not in (reader.fieldnames or [])]
        if absent:
            raise SystemExit(f"{path}: missing columns {absent}; other columns are ignored")
        rows = 0
        scores: list[int] = []
        pairs: list[tuple[int, Fraction | None]] = []
        for line, row in enumerate(reader, start=2):
            rows += 1
            text = (row["C3L Rating"] or "").strip()
            if not text:
                continue
            try:
                score = c3l.parse(text) if "/" in text else c3l.validate(int(text))
            except (c3l.C3LError, ValueError) as error:
                raise SystemExit(f"{path}:{line}: bad C3L Rating {text!r}: {error}") from None
            scores.append(score)
            stars = (row["Star Rating"] or "").strip()
            pairs.append((score, Fraction(stars) if stars else None))
    return rows, scores, pairs


def round_half_up_sqrt(value: Fraction) -> int:
    """Square root of a non-negative fraction, rounded half up, in exact arithmetic."""
    n = isqrt(value.numerator // value.denominator)
    while Fraction(2 * (n + 1) - 1, 2) ** 2 <= value:
        n += 1
    while n > 0 and Fraction(2 * n - 1, 2) ** 2 > value:
        n -= 1
    return n


def percent(part: int, whole: int) -> str:
    """part / whole as a percentage with one decimal, rounded half up."""
    return c3l.to_fixed(Fraction(100 * part, whole), 1)


def compute(
    rows: int,
    scores: list[int],
    pairs: list[tuple[int, Fraction | None]],
    source: str,
) -> dict:
    if not scores:
        raise SystemExit("no rated rows")
    n = len(scores)
    ordered = sorted(scores)
    middle = n // 2
    median = ordered[middle] if n % 2 else c3l.aggregate(ordered[middle - 1 : middle + 1])
    mean_exact = Fraction(sum(scores), n)
    variance = sum((s - mean_exact) ** 2 for s in scores) / (n - 1) if n > 1 else Fraction(0)

    bands = []
    for name in c3l.BANDS:
        low, high = c3l.band_range(name)
        count = sum(1 for s in scores if low <= s <= high)
        bands.append(
            {
                "band": name,
                "low": low,
                "high": high,
                "count": count,
                "share_percent": percent(count, n),
            }
        )

    histogram = []
    for i in range(BIN_COUNT):
        low = i * BIN_WIDTH + 1
        high = (i + 1) * BIN_WIDTH
        histogram.append(
            {"low": low, "high": high, "count": sum(1 for s in scores if low <= s <= high)}
        )

    compared = [(s, stars) for s, stars in pairs if stars is not None]
    matched = sum(1 for s, stars in compared if stars == c3l.quarter_stars(s))
    agreement = {
        "compared": len(compared),
        "matched": matched,
        "rate_percent": percent(matched, len(compared)) if compared else None,
    }

    return {
        "source": source,
        "rows": rows,
        "count_rated": n,
        "mean": c3l.aggregate(scores),
        "median": median,
        "min": ordered[0],
        "max": ordered[-1],
        "standard_deviation": round_half_up_sqrt(variance),
        "bands": bands,
        "histogram_bin_width": BIN_WIDTH,
        "histogram": histogram,
        "star_agreement": agreement,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("csv", type=Path, help="ratings CSV")
    parser.add_argument("--sample", action="store_true", help='record "source": "sample"')
    parser.add_argument("--output", "-o", type=Path, default=Path("paper/stats.json"))
    args = parser.parse_args(argv)

    rows, scores, pairs = read_scores(args.csv)
    stats = compute(rows, scores, pairs, "sample" if args.sample else "ratings")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
