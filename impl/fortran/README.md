# C3L in Fortran 2008

`c3l.f90` is a module that uses only integer kinds (`integer(int64)`). There is no `REAL` or
`DOUBLE PRECISION` anywhere. `test_c3l.f90` replays the flat vectors in `impl/_vectors/`.

## Run

From the repository root:

```sh
gfortran -std=f2008 -Wall -Wextra -fcheck=all -o test_c3l impl/fortran/c3l.f90 impl/fortran/test_c3l.f90
./test_c3l impl/_vectors
```

The last line reads `c3l fortran: replayed 3339 vectors, 0 failed`, and the exit status is 1 if any
vector failed. `scripts/test_impl_vintage.sh fortran` builds into a temporary directory and runs it.

## Operations

| Function | Operation |
| --- | --- |
| `c3l_score_of_json(text)` | validate: the score of the JSON text of a value, or 0 if it is not a JSON integer from 1 to 350 |
| `c3l_band(score)` | band |
| `c3l_parse_hex(hex)` | parse, over the input as hexadecimal bytes |
| `c3l_serialize(json)` | serialize |
| `c3l_aggregate(list)` | aggregate, over a comma-separated list of JSON values |
| `c3l_from_scale(value, max)` | from_scale, over decimal strings, in integer arithmetic only |
| `c3l_half_stars`, `c3l_quarter_stars`, `c3l_ten_point`, `c3l_hundred_point` | the four rounded variants |

Functions that can fail return the text `ERR`. Round half up of `a/b` is `(2a + b) / (2b)` in integer
division, which is exact for non-negative operands.

## Not covered

`to_scale` is not implemented, because its exact result is a fraction and the module has no
fraction type. `c3l_from_scale` returns `RANGE` and not a result for a decimal with more than 12 digits
or a value or maximum with more than 4 decimal places, so that the products stay inside 64 bits. No vector
reaches those limits.
