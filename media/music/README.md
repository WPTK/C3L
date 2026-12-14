# Music

`generate.py SCORE` writes a LilyPond score for a C3L score. The five bands are five pitches
and five dynamics, rising from Poor to Excellent:

| Band | Pitch | Dynamic |
| --- | --- | --- |
| Poor | c' | pp |
| Fair | d' | p |
| Average | e' | mf |
| Good | g' | f |
| Excellent | a' | ff |

The score is one whole note at its band's pitch and dynamic, and the serialization is the lyric.
`score-267.ly` is the committed example (`python media/music/generate.py --example`).

Check: `python media/music/check.py` reads the pitch, dynamic and lyric back out of the
generated source for all 350 scores and compares them with `c3l.band` and `c3l.parse`, then
compiles the band boundaries and 267 with `lilypond` to PDF and MIDI.

The check proves the source is right and compiles. It does not listen to the audio.
