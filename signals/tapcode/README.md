# Tap code

The tap code is a 5x5 Polybius square: a letter is sent as the taps of its row, a pause, then the taps of its
column. K is sent as C. This encoding keeps the square and extends it with rows below, for digits and the slash:

| Row | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 1 | A | B | C | D | E |
| 2 | F | G | H | I | J |
| 3 | L | M | N | O | P |
| 4 | Q | R | S | T | U |
| 5 | V | W | X | Y | Z |
| 6 | 0 | 1 | 2 | 3 | 4 |
| 7 | 5 | 6 | 7 | 8 | 9 |
| 8 | / | | | | |

Only the rows 6 to 8 are an extension; rows 1 to 5 are the usual code. The characters sent are the serialization
and its check digit, so `2` is six taps then three taps.

Text (`example/267.txt`): one line per character, the row taps as dots, a space, the column taps as dots.

Audio (`267.wav`, built in CI, not committed): mono, 16-bit, 8000 Hz. A tap is a 4 ms click, a 1500 Hz sine under a
raised-cosine window at 0.8 of full scale. The time from one click to the next is 100 ms inside a group, 400 ms
between the row group and the column group, 1000 ms between characters, with 500 ms of silence before the first
click and after the last.

Decoders: `decode_text` and `decode_wav` (standard `wave`). The WAV decoder takes a 2 ms envelope, finds click onsets
at a quarter of the peak, and classes the gap to the next click: under 250 ms the same group, under 700 ms the
next group of the same character, under 1700 ms the next character, otherwise rejected. Groups must pair up into
characters. Result: 350 of 350 scores round-trip through both (`python -m signals.tapcode verify`).
