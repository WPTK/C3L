# C3L in Pkl

`c3l.pkl`, module `org.wptk.c3l`. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point).

`Score` is `Int(this >= 1 && this <= 350)`; `Serialized` is a `String` that matches the canonical
pattern; `Band` is a union of the five names; `bandRanges` lists the ranges. Functions
(`isValid`, `band`, `serialize`, `parse`, `aggregate`, `halfStars`, `quarterStars`, `tenPoint`,
`hundredPoint`) take `Any` where input can be wrong and return `null` for input they reject.
Rounding is `(2a + b) ~/ (2b)`.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l.test.pkl` replays it as `pkl test` facts.

## Run

```
pkl test c3l.test.pkl
```

Tested with Pkl 0.33.1. Not covered: a record class.

All of it runs with `scripts/check_config_languages.sh pkl`.

Maintained by WPTK. MIT license.
