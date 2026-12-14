# Flag semaphore and numeral pennants

## Semaphore

Each arm points in one of eight directions 45 degrees apart. Numbered as the viewer sees the signaller, from
straight down and turning clockwise: 0 down, 1 lower left, 2 left, 3 upper left, 4 up, 5 upper right, 6 right,
7 lower right. A position is the two arm directions, smaller number first. The positions of the letters A to I
and K, which carry the digits, are the standard semaphore chart:

| Digit | Letter | Position | Digit | Letter | Position |
| --- | --- | --- | --- | --- | --- |
| 1 | A | 0 1 | 6 | F | 0 6 |
| 2 | B | 0 2 | 7 | G | 0 7 |
| 3 | C | 0 3 | 8 | H | 1 2 |
| 4 | D | 0 4 | 9 | I | 1 3 |
| 5 | E | 0 5 | 0 | K | 1 4 |

The numerals sign (positions 3 and 7, one arm upper left and one lower right) comes first, then the digits.
The slash has no semaphore sign, so it is sent as the rest position, `0 0`, both arms down, which in semaphore
also marks a space. The last sign is the check digit. 267/350 is the numerals sign, 2, 6, 7, rest, 3, 5, 0, 3.

Position list (`example/267.semaphore.txt`): one sign per line, a label (`numerals`, a digit or `rest`) and the two
direction numbers. The decoder reads the numbers, and rejects a line whose label does not match its positions.
Drawing (`example/267.semaphore.svg`): one figure per sign, each arm a line with a grey square flag at its end;
the label and the direction numbers are printed under each figure. The chart is the usual one, but the
arm numbering and the choice of the rest position for the slash are this encoding's rules.

## International Code of Signals numeral pennants

The digits 0 to 9 are the numeral pennants 0 to 9 and the slash is the code and answering pennant. The list
(`example/267.pennants.txt`) has one token per line, a digit or `code`. The drawing (`example/267.pennants.svg`)
shows each pennant as an outline, grey for numeral pennants and white for the code pennant, labelled with its
digit and its name instead of the colours of the real flags. The check digit is the last pennant.

Decoders: `decode_position_list` and `decode_pennant_list`. Result: 350 of 350 scores round-trip through both
(`python -m signals.semaphore verify`).
