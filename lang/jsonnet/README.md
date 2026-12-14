# C3L in Jsonnet

`c3l.libsonnet`. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point).

Functions return `null` for input they reject; `assertScore` and `assertSerialized` stop
evaluation instead. Rounding is integer arithmetic with `%`. Jsonnet has no regular expressions
(go-jsonnet 0.22 has no `std.regexFullMatch`), so `isSerialized` follows the parse algorithm of the
spec step by step: one slash, denominator `350`, one to three digits, no leading zero, at most 350.
`bandRanges` lists the bands.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l_test.jsonnet` replays it with `assert` and evaluates to `{ok: true}`.

## Run

```
jsonnet c3l_test.jsonnet
```

Tested with go-jsonnet v0.22.0.

All of it runs with `scripts/check_config_languages.sh jsonnet`.

Maintained by WPTK. MIT license.
