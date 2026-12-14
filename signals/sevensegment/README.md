# Seven-segment display and 5x7 dot matrix

No standard fixes the glyphs, so this folder defines them. Segments are a (top), b (upper right), c (lower
right), d (bottom), e (lower left), f (upper left), g (middle).

| Character | Segments | Bits a to g |
| --- | --- | --- |
| 0 | a b c d e f | 1111110 |
| 1 | b c | 0110000 |
| 2 | a b d e g | 1101101 |
| 3 | a b c d g | 1111001 |
| 4 | b c f g | 0110011 |
| 5 | a c d f g | 1011011 |
| 6 | a c d e f g | 1011111 |
| 7 | a b c | 1110000 |
| 8 | a b c d e f g | 1111111 |
| 9 | a b c d f g | 1111011 |
| / | b e g | 0100101 |

The 6 and 9 have tails. A seven-segment display has no slash; the slash here is the diagonal b, e and g, which
no digit uses. The display shows the serialization and its check digit, one cell per character.

- `example/267.bits.txt`: one line of seven bits (a to g, `1` lit) per cell.
- `example/267.svg`: one `<g>` per cell with seven polygons in the order a to g, lit segments black, unlit light
  grey (`#e6e6e6`).
- `example/267.dots.txt`: the 5x7 dot matrix, seven lines, cells separated by a space, `#` lit and `.` off. The
  glyphs are the table in `signals/sevensegment/__init__.py`; the slash is the diagonal from upper right to lower left.
- `example/267.dots.svg`: the same as 35 circles per cell, lit black, off light grey.

Decoders: `decode_bit_table`, `decode_svg`, `decode_dot_matrix`, `decode_matrix_svg`. A pattern that is not
one of the eleven is rejected. Result: 350 of 350 scores round-trip through all four
(`python -m signals.sevensegment verify`).
