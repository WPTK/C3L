# Drawing a score with dice

Because 350 = 10 x 7 x 5, three dice give every score exactly once.

## Method A: d10, d7 and d5

Roll one ten-sided die (faces 1 to 10), one seven-sided die (faces 1 to 7) and one five-sided die (faces 1 to 5), all
fair. The score is

```
score = (d10 - 1) + 10 * (d7 - 1) + 70 * (d5 - 1) + 1
```

There are 10 x 7 x 5 = 350 outcomes and each gives a different score from 1 to 350, so every score has probability
1/350. The d5 is the band number: 1 Poor, 2 Fair, 3 Average, 4 Good, 5 Excellent. If the ten-sided die is numbered 0 to 9,
use its face plus 1. A fair five-sided die can be made from a d10 (1-2 is 1, 3-4 is 2, and so on) and a seven-sided
die is sold as a heptagonal trapezohedron; where either is missing, use method B.

## Method B: six-sided dice only, with rejection

1. Roll four d6 in order, giving faces a, b, c, d (1 to 6).
2. Read them as a base-6 number: `v = 216 (a-1) + 36 (b-1) + 6 (c-1) + (d-1)`, from 0 to 1295.
3. If `v` is 1050 or more, ignore the roll and go back to step 1.
4. Otherwise the score is `(v mod 350) + 1`.

The accepted values are 0 to 1049, which is 3 x 350, so each score comes from exactly 3 outcomes. Each attempt is
accepted with probability 1050/1296 = 175/216. The number of attempts is geometric, so the expected number of dice is
4 x 216/175 = 864/175, about 4.94.

## Check

`check.py` enumerates all 350 outcomes of method A and all 1296 outcomes of method B and asserts that every score is
hit exactly 1 and exactly 3 times, that 246 outcomes are rejected, that the d5 equals the band, and that the expected
number of dice is exactly the fraction 864/175. It uses no random number generator. The same functions are in
`../procedures.py`.
