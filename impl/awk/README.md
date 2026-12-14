# C3L in POSIX awk

`c3l.awk` is a library of functions, written to run under POSIX awk, gawk and mawk. `test.awk` replays
the flat vectors in `impl/_vectors/`.

## Run

From the repository root:

```sh
awk -v dir=impl/_vectors -f impl/awk/c3l.awk -f impl/awk/test.awk
```

The last line reads `c3l awk: replayed 3339 vectors, 0 failed`, and the exit status is 1 if any vector
failed. `scripts/test_impl_vintage.sh awk` runs it under gawk and mawk.

## Operations

| Function | Operation |
| --- | --- |
| `c3l_validate(json)`, `c3l_is_valid(json)` | validate. The argument is the JSON text of the value, so `267.5`, `"267"` and `null` are rejected. |
| `c3l_band(score)` | band |
| `c3l_parse(hex)` | parse. The argument is the input as hexadecimal bytes, so a tab, a newline or a non-ASCII character reaches the parser as the bytes it is. |
| `c3l_serialize(json)` | serialize |
| `c3l_aggregate(list)` | aggregate, over a comma-separated list of JSON values |
| `c3l_from_scale(value, max)` | from_scale, over decimal strings, in integer arithmetic only |
| `c3l_half_stars`, `c3l_quarter_stars`, `c3l_ten_point`, `c3l_hundred_point` | the four rounded variants |

All of them return the text `ERR` for an input that C3L rejects. Round half up is
`floor((2a + b) / 2b)` on whole numbers. Division uses `%` to stay exact.

## Not covered

`to_scale` is not implemented, because its exact result is a fraction and awk has no exact fractions.
`c3l_from_scale` returns `RANGE` and not a result if an operand reaches 2^52, because awk numbers are
doubles and a larger operand would not be exact. No vector reaches that limit.
