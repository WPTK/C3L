# C3L in Gforth

`c3l.fs` is a set of words that use single-cell integers only (64-bit cells are assumed). `test_c3l.fs`
replays the flat vectors in `impl/_vectors/`.

## Run

From the repository root:

```sh
gforth impl/forth/test_c3l.fs
```

The vector directory is `impl/_vectors`, or the value of the environment variable `C3L_VECTORS`. The last
line reads `c3l forth: replayed 3339 vectors, 0 failed`. A mismatch prints a `FAIL` line first.

Gforth 0.7.3, the version in Ubuntu 24.04, does not pass the argument of `(bye)` on as the process exit
status. `scripts/test_impl_vintage.sh forth` therefore reads the summary line and fails unless it reports
`0 failed` and a non-zero count.

## Words

| Word | Operation |
| --- | --- |
| `json>score ( c-addr u -- score )` | validate: the score of the JSON text of a value, or 0 |
| `band ( score -- c-addr u )` | band |
| `parse-text ( hex-addr u -- c-addr u )` | parse, over the input as hexadecimal bytes |
| `serialize ( c-addr u -- c-addr u )` | serialize |
| `aggregate ( c-addr u -- c-addr u )` | aggregate, over a comma-separated list of JSON values |
| `from-scale ( v-addr u m-addr u -- c-addr u )` | from_scale, over decimal strings |
| `half-stars`, `quarter-stars`, `ten-point`, `hundred-point` `( w -- c-addr u )` | the four rounded variants |

A rejected input gives the text `ERR`. Round half up of `a/b` is `floor((2a + b) / 2b)` with the floored
division `/`.

## Not covered

`to_scale` is not implemented, because its exact result is a fraction. `from-scale` gives `RANGE` and no
result for a decimal with more than 12 digits or more than 4 decimal places, so that products stay inside
a 64-bit cell.
