# Unified English Braille

Source: Rules of Unified English Braille (International Council on English Braille, 2013): the numeric
indicator, the digits as the cells of a to j, and the slash. Code points: Unicode Braille Patterns,
U+2800 to U+28FF, where dot 1 is bit 0 and dot 6 is bit 5 of the offset from U+2800.

Rule for the text `267/3503` (the serialization and its check digit, see `../README.md`):

- A run of digits is the numeric indicator, dots 3456 (U+283C), then one cell per digit. The digits 1 to 9 and 0 are
  the cells of a to j: dots 1; 12; 14; 145; 15; 124; 1245; 125; 24; 245.
- The slash is dots 456 (U+2838) then dots 34 (U+280C). Numeric mode ends there, so the numeric indicator is
  written again before the next digit.
- 267/350 plus its check digit 3 is `⠼⠃⠋⠛⠸⠌⠼⠉⠑⠚⠉`.

`example/267.svg` draws the cells for a printable page: three rows by two columns of circles per cell, dot 1
top left, dot 4 top right. A filled black circle is a raised dot and an open circle with a grey outline is a flat
position. Cell pitch is 36 units, dot columns 14 units apart, rows 14 units apart.

Decoders: `signals.braille.decode` reads the braille characters; `signals.braille.decode_svg` reads the SVG
circle coordinates and fills (not the text label), builds each cell's dot mask, and requires all six positions of
every cell. Result: 350 of 350 scores round-trip through both (`python -m signals.braille verify`).
