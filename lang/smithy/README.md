# C3L in Smithy

Smithy 2.0 model in `c3l.smithy`, namespace `org.wptk.c3l`. Declarative only.

Enforced: `Score` is an integer with `@range(min: 1, max: 350)`; `SerializedScore` has
`@pattern` for `N/350` with N from 1 to 350; `Band` is an enum of the five band names
(Poor 1-70, Fair 71-140, Average 141-210, Good 211-280, Excellent 281-350, written in the
doc comment); `Rating` requires `title` and `score`; `authors` and `dates` are non-empty lists,
dates match `YYYY-MM-DD`.

Not enforced: that the band or the serialized form agrees with the score. Smithy has no
cross-field rules. No functions: validate, band, parse and the rest are not expressed.

## Run

```
smithy validate c3l.smithy
smithy validate c3l.smithy examples/valid-full.smithy
```

Tested with Smithy CLI 1.75.1. Each instance is a model that applies `@examples` to the
operation `RateWork`; Smithy checks the example input against `Rating`, including `@range` and `@pattern`.

| File | Result |
| --- | --- |
| `examples/invalid-missing-title.smithy` | rejected |
| `examples/invalid-score-351.smithy` | rejected |
| `examples/invalid-score-decimal.smithy` | rejected |
| `examples/invalid-score-zero.smithy` | rejected |
| `examples/invalid-serialized-denominator.smithy` | rejected |
| `examples/invalid-serialized-leading-zero.smithy` | rejected |
| `examples/valid-band-edge.smithy` | accepted |
| `examples/valid-full.smithy` | accepted |
| `examples/valid-minimal.smithy` | accepted |

All of it runs with `scripts/check_config_languages.sh smithy`.

Maintained by WPTK. MIT license.
