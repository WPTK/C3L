# C3L in KCL

`c3l.k`. Full: validate, band, parse, serialize, aggregate and the four rounded variants (half stars, quarter stars, ten point, hundred point), plus a `Record` schema with a `check:` block.

Lambdas (`is_valid`, `band_of`, `serialize`, `parse`, `aggregate`, `half_stars`, `quarter_stars`,
`ten_point`, `hundred_point`) return `None` for input they reject. `Record` checks the score, that
`band` and `serialized` agree with it, and that `authors` and `dates` are non-empty and dated
`YYYY-MM-DD`. Rounding is `(2 * a + b) // (2 * b)`.

`testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date. `c3l_check.k` replays it with `assert`.

## Run

```
kcl run c3l.k c3l_check.k
kcl vet examples/valid-full.json c3l.k -s Record
```

Tested with KCL v0.13.3.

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

All of it runs with `scripts/check_config_languages.sh kcl`.

Maintained by WPTK. MIT license.
