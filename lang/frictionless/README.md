# C3L in Frictionless

`c3l.schema.json`, a Frictionless Table Schema for a CSV file with the columns
`title,score,serialized,band,review`. Declarative.

Enforced: `title` is required and not empty; `score` is a required integer with `minimum` 1 and
`maximum` 350; `serialized`, when present, matches the canonical `pattern`; `band`, when present, is
one of the five names (Poor 1-70, Fair 71-140, Average 141-210, Good 211-280, Excellent 281-350).
An empty cell counts as missing.

Not enforced: that the band or the serialized form agrees with the score. No functions.

## Run

```
frictionless validate examples/valid-ratings.csv --schema c3l.schema.json
```

Tested with frictionless 5.21.0. The command exits with 1 for an invalid table.

| File | Result |
| --- | --- |
| `examples/invalid-band-name.csv` | rejected |
| `examples/invalid-missing-score.csv` | rejected |
| `examples/invalid-missing-title.csv` | rejected |
| `examples/invalid-score-351.csv` | rejected |
| `examples/invalid-score-decimal.csv` | rejected |
| `examples/invalid-score-text.csv` | rejected |
| `examples/invalid-score-zero.csv` | rejected |
| `examples/invalid-serialized-denominator.csv` | rejected |
| `examples/invalid-serialized-leading-zero.csv` | rejected |
| `examples/invalid-serialized-space.csv` | rejected |
| `examples/valid-ratings.csv` | accepted |

All of it runs with `scripts/check_config_languages.sh frictionless`.

Maintained by WPTK. MIT license.
