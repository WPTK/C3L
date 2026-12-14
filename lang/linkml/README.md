# C3L in LinkML

`c3l.yaml`, a LinkML schema. Declarative.

Enforced: `Score` is an integer with `minimum_value: 1` and `maximum_value: 350`; `SerializedScore`
has the canonical `pattern`; `Band` is an enum of the five names; `Rating` requires `title` and
`score`, has non-empty `authors` and `dates`, and five `rules` that tie each band to its score
range (Poor 1-70, Fair 71-140, Average 141-210, Good 211-280, Excellent 281-350).

Not enforced: that the serialized form equals the score. No functions.

## Run

```
linkml-validate c3l.yaml
linkml-validate -s c3l.yaml -C Rating examples/valid-full.json
linkml lint c3l.yaml
```

Tested with LinkML 1.12.1. `linkml lint` reports warnings only: enum value names are not upper
case, because the permissible values have to be the band names themselves.

| File | Result |
| --- | --- |
| `examples/invalid-band-mismatch.json` | rejected |
| `examples/invalid-missing-title.json` | rejected |
| `examples/invalid-score-351.json` | rejected |
| `examples/invalid-score-decimal.json` | rejected |
| `examples/invalid-score-zero.json` | rejected |
| `examples/invalid-serialized-denominator.json` | rejected |
| `examples/invalid-serialized-leading-zero.json` | rejected |
| `examples/valid-band-edge.json` | accepted |
| `examples/valid-full.json` | accepted |
| `examples/valid-minimal.json` | accepted |

All of it runs with `scripts/check_config_languages.sh linkml`.

Maintained by WPTK. MIT license.
