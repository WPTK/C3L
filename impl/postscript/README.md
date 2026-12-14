# C3L in PostScript

Three files, all for Ghostscript:

- `c3l.ps` defines the dictionary `c3l` with the procedures. Integers only; Ghostscript integers are 64 bits.
- `test_c3l.ps` replays the flat vectors in `impl/_vectors/`.
- `chart.ps` typesets a one-page conversion chart for a score.

## Run the vectors

From the repository root:

```sh
for op in validate band parse serialize aggregate from_scale rounded; do
  echo "@@$op"; cat impl/_vectors/$op.tsv
done | gs -q -dNODISPLAY -dBATCH impl/postscript/c3l.ps impl/postscript/test_c3l.ps
```

The program reads the vector files from standard input, each introduced by a line `@@name`. Standard input is
always readable, so the program does not depend on Ghostscript's file permission rules (`-dSAFER`, the
default). The last line reads `c3l postscript: replayed 3339 vectors, 0 failed`. On a mismatch the program then
raises an undefined-name error on purpose, so Ghostscript exits with status 1.
`scripts/test_impl_vintage.sh postscript` runs this and the chart.

## Make the chart

```sh
gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=chart.pdf -dC3LSCORE=267 \
   impl/postscript/c3l.ps impl/postscript/chart.ps
```

`C3LSCORE` is the score, 1 to 350, and defaults to 267. The page shows the score as `267/350`, its band and
range, a five-band bar with a marker, and a table of the serialization, band, band number, half-star,
quarter-star, ten-point and hundred-point values. A score outside 1 to 350 stops with an error.

## Procedures

All are in the dictionary `c3l`; use `c3l begin`. Strings go in and strings come out, and a rejected input
gives `(ERR)`.

| Procedure | Operation |
| --- | --- |
| `json-score` | validate: the score of the JSON text of a value, or 0 |
| `band` | band, from a score |
| `parse-hex` | parse, over the input as hexadecimal bytes |
| `serialize` | serialize, over the JSON text of a score |
| `aggregate` | aggregate, over a comma-separated list of JSON values |
| `from-scale` | from_scale, over decimal strings |
| `half-stars`, `quarter-stars`, `ten-point`, `hundred-point` | the four rounded variants |

Round half up of `a/b` is `(2a + b) idiv 2b`.

## Not covered

`to_scale` is not implemented, because its exact result is a fraction. `from-scale` gives `(RANGE)` for a
decimal with more than 12 digits or more than 4 decimal places.
