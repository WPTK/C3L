"""Chance procedures that draw a uniformly random C3L score (standard library only).

All three procedures are written as pure functions of the physical outcomes, so a check can run through
every outcome and prove uniformity exactly. None of them uses a random number generator.
"""

from __future__ import annotations

import itertools
from collections import Counter
from fractions import Fraction

D6_DICE = 4
D6_ACCEPT = 1050  # 3 * 350, the largest multiple of 350 that fits in 6**4 = 1296
CARD_ACCEPT = 2450  # 7 * 350, the largest multiple of 350 that fits in 52**2 = 2704

RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("clubs", "diamonds", "hearts", "spades")


def dice_score(d10: int, d7: int, d5: int) -> int:
    """Score from one d10 (faces 1 to 10), one d7 (1 to 7) and one d5 (1 to 5).

    score = (d10 - 1) + 10 * (d7 - 1) + 70 * (d5 - 1) + 1. The d5 is the band number.
    """
    if not (1 <= d10 <= 10 and 1 <= d7 <= 7 and 1 <= d5 <= 5):
        raise ValueError("die face out of range")
    return (d10 - 1) + 10 * (d7 - 1) + 70 * (d5 - 1) + 1


def d6_attempt(rolls: tuple[int, ...]) -> int | None:
    """One attempt of the six-sided method: four d6 read as a base-6 number, or None to roll again."""
    if len(rolls) != D6_DICE or not all(1 <= r <= 6 for r in rolls):
        raise ValueError("need four six-sided faces")
    value = 0
    for r in rolls:
        value = value * 6 + (r - 1)
    return value % 350 + 1 if value < D6_ACCEPT else None


def card_index(rank: int, suit: int) -> int:
    """Index 0 to 51 of a card: 13 * suit + rank, rank 0 (ace) to 12 (king), suit 0 (clubs) to 3 (spades)."""
    if not (0 <= rank < 13 and 0 <= suit < 4):
        raise ValueError("card out of range")
    return 13 * suit + rank


def card_attempt(first: int, second: int) -> int | None:
    """One attempt of the card method from two card indexes, or None to draw again."""
    if not (0 <= first < 52 and 0 <= second < 52):
        raise ValueError("card index out of range")
    value = 52 * first + second
    return value % 350 + 1 if value < CARD_ACCEPT else None


def dice_counts() -> Counter:
    return Counter(
        dice_score(a, b, c) for a, b, c in itertools.product(range(1, 11), range(1, 8), range(1, 6))
    )


def d6_counts() -> tuple[Counter, int]:
    """(accepted outcomes per score, rejected outcomes) over all 6**4 outcomes."""
    counts: Counter = Counter()
    rejected = 0
    for rolls in itertools.product(range(1, 7), repeat=D6_DICE):
        score = d6_attempt(rolls)
        if score is None:
            rejected += 1
        else:
            counts[score] += 1
    return counts, rejected


def card_counts() -> tuple[Counter, int]:
    counts: Counter = Counter()
    rejected = 0
    for first, second in itertools.product(range(52), repeat=2):
        score = card_attempt(first, second)
        if score is None:
            rejected += 1
        else:
            counts[score] += 1
    return counts, rejected


def expected_d6_dice() -> Fraction:
    """Expected number of dice rolled: 4 dice per attempt, attempts geometric with success 1050/1296."""
    return D6_DICE * Fraction(6**D6_DICE, D6_ACCEPT)


def expected_cards() -> Fraction:
    return 2 * Fraction(52**2, CARD_ACCEPT)
