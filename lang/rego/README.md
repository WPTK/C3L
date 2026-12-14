# C3L in Rego

`c3l.rego`, package `org.wptk.c3l`, for Open Policy Agent. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point).

`is_valid` is a function with a default of `false`, so it answers for any input. The other
functions are undefined for input they reject, which a policy reads as a denial. The parse
pattern is `serialized_pattern`. Rounding uses integer arithmetic, `idiv((2 * a) + b, 2 * b)`.
Rounded values are returned as strings, as in the vectors.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l_test.rego` replays it. Not covered: a record rule.

## Run

```
opa test --fail-on-empty .
```

Tested with OPA v1.23.2 (Rego v1 syntax).

All of it runs with `scripts/check_config_languages.sh rego`.

Maintained by WPTK. MIT license.
