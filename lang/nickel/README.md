# C3L in Nickel

`c3l.ncl` evaluates to one record of values and functions. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point).

Contracts: `Score` (an integer from 1 to 350), `Serialized` (the canonical pattern) and `Band`
(an enum). Functions return `null` for input they reject. Nickel numbers are exact rationals, so
rounding is `std.number.floor ((2 * a + b) / (2 * b))`.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l_test.ncl` replays it and evaluates to a record of `true` values, or stops at the
first failing case.

## Run

```
nickel eval c3l_test.ncl
```

Tested with Nickel 1.18.0. Not covered: a record contract.

All of it runs with `scripts/check_config_languages.sh nickel`.

Maintained by WPTK. MIT license.
