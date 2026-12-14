# IBM 80-column punched card

Source: Hollerith code as assigned on the IBM 029 keypunch. The card has 80 columns and 12 rows, top to bottom
12, 11, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9. A digit is one punch in the row of that digit. The slash is two punches in
one column, rows 0 and 1.

Rule: column 1 onward holds the characters of the serialization and its check digit, one per column; the rest
of the card is blank. 267/350 is `267/3503` in columns 1 to 8.

Hole map (`example/267.txt`): twelve lines, one per row, each a two-character row label (right aligned), a space,
and 80 characters, `O` for a hole and `.` for none. Card drawing (`example/267.svg`): a rectangle per hole, black,
6 by 9 units, at x = 20 + 10 x column and y = 30 + 14 x row index, on a white card with a grey outline; the grey
row numbers and the text label are not read.

Decoders: `decode_hole_map` and `decode_svg` rebuild the set of punched rows of each column and map it back: no
punch is blank (only trailing columns may be blank), one punch in rows 0 to 9 is a digit, rows 0 and 1 together
are the slash, any other combination is rejected. Result: 350 of 350 scores round-trip through both
(`python -m signals.punchcard verify`).
