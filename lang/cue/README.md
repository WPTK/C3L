# C3L in CUE

`c3l.cue` is package `c3l`. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point), plus a closed `#Record` definition.

CUE has no functions, so each operation is a definition with inputs and an `out` field, for
example `(#BandOf & {score: 211}).out`. `#Score` is `int & >=1 & <=350`; `#Serialized` is the
canonical pattern; `#BandRanges` lists the five bands. `#Record` also checks that `band` and
`serialized` agree with `score`.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l_check.cue` unifies every case with the result the definitions compute, so a wrong
result is a conflict and `cue vet` fails. Rounded values use integer arithmetic,
`round(a/b) = floor((2a + b) / (2b))`. Errors are `ok: false` fields, not exceptions.

## Run

```
cue vet -c c3l.cue c3l_check.cue testdata.json
cue vet -c -d '#Record' c3l.cue examples/valid-full.json
```

Tested with CUE v0.18.0. Files whose name ends in `_test.cue` are skipped by `cue vet`, which is
why the checks are in `c3l_check.cue`.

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

All of it runs with `scripts/check_config_languages.sh cue`.

Maintained by WPTK. MIT license.
