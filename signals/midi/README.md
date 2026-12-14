# Standard MIDI File

Source: Standard MIDI Files 1.0 specification (MIDI Manufacturers Association and Association of Musical
Electronics Industry). Format 0, one track, 480 ticks per quarter note, tempo 500000 microseconds per quarter
(120 beats per minute), channel 0, every note an eighth note (240 ticks) at velocity 80.

One pitch per character:

| Character | Note |
| --- | --- |
| digits 0 to 9 | 60 to 69 (C4 up to A4) |
| slash | 70 (B-flat 4) |
| band Poor, Fair, Average, Good, Excellent | 72, 73, 74, 75, 76 |

The notes are the characters of `N/350`, then one note for the band of the score, then one note for the check
digit as a digit pitch. 267 is Good, so its notes are 62 66 67 70 63 65 60, 75, 63 (`example/267.notes.txt`).

Decoders: `signals.midi.decode` (standard library) reads the header and track bytes, pairs each note-on with its
note-off, checks the band note against `c3l.band`, and finally requires the file to equal the canonical encoding
of the decoded score, so a changed byte anywhere is rejected. `python -m signals.midi.check_mido` reads each file
with `mido` (pip) and compares the format, ticks per beat, note-on and note-off pitches with the encoder's list
for all 350 scores. Result: 350 of 350 scores round-trip through the stdlib decoder
(`python -m signals.midi verify`).
