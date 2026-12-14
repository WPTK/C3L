# Roman numerals

`267/350` is written `CCLXVII/CCCL`. The scale is named after CCCL, which is 350.

Rule: the numerator and the denominator are Roman numerals joined by the ASCII slash. The denominator is
exactly `CCCL`. The numerator is the score in the canonical subtractive form: upper case, no repeated symbol
more than three times, and the subtractive pairs IV, IX, XL, XC only (the largest symbol needed is C). The
numeral is built greedily from 100, 90, 50, 40, 10, 9, 5, 4, 1.

Decoder: `signals.roman.decode`, a strict parser. It accepts only strings that match the canonical pattern and
are equal to the re-encoding of their value, then passes `N/350` to `c3l.parse`. `IIII`, `IC`, `VX`, lower
case, a missing numerator, a numerator over 350 and any other denominator are rejected.

Example for 267: `example/267.txt`. Result: 350 of 350 scores round-trip (`python -m signals.roman verify`).
