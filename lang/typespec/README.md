# C3L in TypeSpec

`main.tsp`, namespace `Org.Wptk.C3L`, emits JSON Schema (draft 2020-12) with `@typespec/json-schema`.
Declarative.

Enforced: `Score` has `@minValue(1)` and `@maxValue(350)` on an integer; `SerializedScore` has the
canonical `@pattern`; `Band` is an enum of the five names; `Rating` requires `title` and `score`,
has non-empty `authors` and `dates` with `@minItems(1)`, and allows no other properties.

Not enforced: that the band or the serialized form agrees with the score. No functions.

## Run

```
npm install
npx tsp compile .
python check_schema.py
```

Tested with TypeSpec compiler and json-schema emitter 1.19.0 (pinned in `package.json`) and
jsonschema 4.26.0. `check_schema.py` compares the emitted bounds, pattern and band names with the
C3L rules, then validates the instances. `tsp-output/` and `node_modules/` are not committed.

| File | Result |
| --- | --- |
| `examples/invalid-missing-title.json` | rejected |
| `examples/invalid-score-351.json` | rejected |
| `examples/invalid-score-decimal.json` | rejected |
| `examples/invalid-score-zero.json` | rejected |
| `examples/invalid-serialized-denominator.json` | rejected |
| `examples/invalid-serialized-leading-zero.json` | rejected |
| `examples/valid-band-edge.json` | accepted |
| `examples/valid-full.json` | accepted |
| `examples/valid-minimal.json` | accepted |

All of it runs with `scripts/check_config_languages.sh typespec`.

Maintained by WPTK. MIT license.
