# Five-level punched paper tape

Source: ITU-T Recommendation S.1, International Telegraph Alphabet No. 2 (ITA2, the Baudot-Murray code). Each
character is five bits, channel 1 being bit 1 (the least significant), plus a feed hole that is always punched.
In the figures case the keys Q W E R T Y U I O P give 1 2 3 4 5 6 7 8 9 0 and X gives the slash. Code values:

| Key | Figure | Bits (5 to 1) | Key | Figure | Bits (5 to 1) |
| --- | --- | --- | --- | --- | --- |
| Q | 1 | 10111 | P | 0 | 10110 |
| W | 2 | 10011 | X | / | 11101 |
| E | 3 | 00001 | Figure shift | | 11011 |
| R | 4 | 01010 | Blank | | 00000 |
| T | 5 | 10000 | | | |
| Y | 6 | 10101 | | | |
| U | 7 | 00111 | | | |
| I | 8 | 00110 | | | |
| O | 9 | 11000 | | | |

Rule: two blank frames, the figure shift, the characters of the serialization and its check digit in the figures
case, two blank frames. 267/350 is seven characters and the check digit makes eight, so the tape has 2 + 1 + 8 + 2 = 13 frames.

Hole map (`example/267.txt`): one line per frame of six positions in the order channel 1, channel 2, feed hole,
channel 3, channel 4, channel 5, with the feed hole between channels 2 and 3 as on 5-level tape. `O` is a data hole,
`*` the feed hole, `.` no hole. Drawing (`example/267.svg`): tape frames left to right, data holes as circles of
radius 6 and feed holes of radius 3, 16 units apart.

Decoders: `decode_hole_map` and `decode_svg` rebuild each frame's code (a missing feed hole is rejected), check
the leader, trailer and figure shift, map the codes back through the table and accept only figures in the
text. Result: 350 of 350 scores round-trip through both (`python -m signals.papertape verify`).
