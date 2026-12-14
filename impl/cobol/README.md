# C3L in GnuCOBOL

`c3l.cob` is one program in **free format** (`>>SOURCE FORMAT IS FREE`). The operations are paragraphs,
and the driver replays the flat vectors in `impl/_vectors/`.

## Run

From the repository root:

```sh
cobc -x -free -debug -o c3l impl/cobol/c3l.cob
./c3l impl/_vectors
```

The last line reads `c3l cobol: replayed 3339 vectors, 0 failed`. The exit status is 1 on a mismatch and
2 if a vector file cannot be opened. `scripts/test_impl_vintage.sh cobol` builds into a temporary
directory and runs it.

## Operations

| Paragraph | Operation |
| --- | --- |
| `JSON-SCORE`, `OP-VALIDATE` | validate, over the JSON text of a value |
| `BAND-NAME`, `OP-BAND` | band |
| `PARSE-HEX`, `OP-PARSE` | parse, over the input as hexadecimal bytes |
| `OP-SERIALIZE` | serialize |
| `AGGREGATE-LIST` | aggregate, over a comma-separated list of JSON values |
| `DECIMAL-PARSE`, `SCALE-TO-SCORE` | from_scale, over decimal strings |
| `OP-ROUNDED` | half stars, quarter stars, ten point and hundred point |

All arithmetic is on whole numbers (`COMP-5`). Round half up of `A/B` is `floor((2A + B) / 2B)`;
`DIVIDE ... GIVING` into a whole-number item truncates, which is floor for non-negative operands.
A rejected input gives the text `ERR`.

## Not covered

`to_scale` is not implemented, because its exact result is a fraction. `from_scale` gives `RANGE` and
no result for a decimal with more than 12 digits or more than 4 decimal places, so that products stay
inside 18 digits. No vector reaches those limits.

The vector files contain tab characters. GnuCOBOL 3.2 reads them as data in a `LINE SEQUENTIAL` file.
