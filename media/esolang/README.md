# Programs that print the band

Three programs read a score and print its band name and a line feed.

| File | Language | Input on stdin | Run with |
| --- | --- | --- | --- |
| `band.bf` | Brainfuck | `267` and a line feed | `beef band.bf` |
| `band.spl` | Shakespeare Programming Language | `267` and a line feed | `shakespeare run band.spl` |
| `band.i` | INTERCAL | `TWO SIX SEVEN` and a line feed | `ick band.i`, then `./band` |

`generate.py` writes all three. The decisions come from `c3l.band`; only the encoding is written
in the script. The Brainfuck program reads the digits into three cells and chooses the band
with a decision tree, so it works with 8-bit cells. The Shakespeare program compares the score
with 71, 141, 211 and 281. The INTERCAL program looks the score up in a 350-entry table, then
abstains from the four output statements that are not its band's.

Check: `python media/esolang/check.py brainfuck|shakespeare|intercal` runs the real interpreter
for every score 1 to 350 and compares the output with `c3l.band`. `--stdlib-bf` uses the small
interpreter in `bf.py` instead of beef; the tests use it.

`ick` generates C that newer gcc (C23 default) rejects, so the check builds with
`CC="gcc -std=gnu17"`. Do the same by hand if `ick band.i` fails with "too many arguments".

Behaviour on input that is not a score from 1 to 350 is not defined. The Shakespeare check
starts one interpreter per score and takes several minutes.
