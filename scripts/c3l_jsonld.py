#!/usr/bin/env python3
"""Build Schema.org JSON-LD for C3L ratings. Standard library plus c3l only.

Usage:
    python scripts/c3l_jsonld.py review 267 --title "Example Book One" [--author NAME] [--body TEXT]
    python scripts/c3l_jsonld.py aggregate 267 300 250 --title "Example Book One"

A C3L score is written as a Schema.org Rating with ratingValue = the score,
bestRating = 350 and worstRating = 1. All three are whole numbers. An
aggregate uses c3l.aggregate, which rounds the mean half up to a whole score.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Run straight from a checkout: the package lives in ../src and is not installed.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import c3l  # noqa: E402

CONTEXT = "https://schema.org"
ITEM_TYPE = "Book"


def rating(score: int) -> dict:
    """A Schema.org Rating for one C3L score."""
    return {
        "@type": "Rating",
        "ratingValue": c3l.validate(score),
        "bestRating": c3l.MAX_SCORE,
        "worstRating": c3l.MIN_SCORE,
    }


def review(score: int, title: str, author: str | None = None, body: str | None = None) -> dict:
    """A Schema.org Review whose reviewRating is the C3L score."""
    out: dict = {
        "@context": CONTEXT,
        "@type": "Review",
        "itemReviewed": {"@type": ITEM_TYPE, "name": title},
    }
    if author is not None:
        out["author"] = {"@type": "Person", "name": author}
    out["reviewRating"] = rating(score)
    if body is not None:
        out["reviewBody"] = body
    return out


def aggregate_rating(scores, title: str) -> dict:
    """A Schema.org AggregateRating whose ratingValue is c3l.aggregate(scores)."""
    scores = list(scores)
    value = c3l.aggregate(scores)
    agg = rating(value)
    agg["@type"] = "AggregateRating"
    agg["ratingCount"] = len(scores)
    return {
        "@context": CONTEXT,
        "@type": ITEM_TYPE,
        "name": title,
        "aggregateRating": agg,
    }


def example_review() -> dict:
    """The document committed as jsonld/review.json."""
    return review(
        267,
        "Example Book One",
        author="Example Reviewer",
        body="Invented example review.",
    )


def example_aggregate_rating() -> dict:
    """The document committed as jsonld/aggregate-rating.json."""
    return aggregate_rating([267, 300, 250], "Example Book One")


def dumps(document: dict) -> str:
    """The text form used for the committed examples."""
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Schema.org JSON-LD for C3L ratings.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_review = sub.add_parser("review", help="a Review with a C3L reviewRating")
    p_review.add_argument("score", type=int)
    p_review.add_argument("--title", required=True)
    p_review.add_argument("--author")
    p_review.add_argument("--body")

    p_agg = sub.add_parser("aggregate", help="a Book with an AggregateRating")
    p_agg.add_argument("scores", type=int, nargs="+")
    p_agg.add_argument("--title", required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "review":
            document = review(args.score, args.title, args.author, args.body)
        else:
            document = aggregate_rating(args.scores, args.title)
    except c3l.C3LError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(dumps(document))
    return 0


if __name__ == "__main__":
    sys.exit(main())
