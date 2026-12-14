# Drawing a score with a deck of cards

A standard deck has 52 cards, with no jokers. Two draws make 52 x 52 = 2704 ordered outcomes. The largest multiple of
350 that fits is 7 x 350 = 2450, so 254 outcomes are rejected.

## Procedure

1. Shuffle. Draw one card and write down its index, then put it back.
2. Shuffle again. Draw a second card and write down its index.
3. The index of a card is `13 * suit + rank`, where the suit is 0 clubs, 1 diamonds, 2 hearts, 3 spades, and the rank is
   0 for the ace, 1 for the two, up to 9 for the ten, 10 for the jack, 11 for the queen and 12 for the king. Indexes run
   from 0 (ace of clubs) to 51 (king of spades).
4. Let `v = 52 * first + second`, from 0 to 2703.
5. If `v` is 2450 or more, start again from step 1.
6. Otherwise the score is `(v mod 350) + 1`.

Each score comes from exactly 7 of the 2450 accepted outcomes, so every score has probability 1/350. Each attempt is
accepted with probability 2450/2704 = 1225/1352. The expected number of attempts is 1352/1225, so the expected number of
cards drawn is 2 x 1352/1225 = 2704/1225, about 2.21.

## Check

`check.py` enumerates all 2704 ordered pairs and asserts that the index map is a bijection onto 0 to 51, that every score
is hit exactly 7 times, that 254 outcomes are rejected, and that the expected number of cards is the exact fraction
2704/1225. It uses no random number generator. The same functions are in `../procedures.py`.
