# C3L in CEL

Five Common Expression Language expressions in `expressions/`, each over one variable `x`:

- `valid.cel`: is `x` an integer from 1 to 350.
- `band.cel`: the band name, or the empty string if `x` is not a valid score.
- `serialized.cel`: does `x` match the canonical serialization pattern.
- `parse.cel`: the score in a serialized score, or `0` (never a valid score) if `x` is not one.
- `serialize.cel`: `N/350`, or the empty string.

`main.go` compiles them with cel-go and replays `testdata.json` over them. `testdata.json` is generated from `vectors/c3l-vectors.json` by `scripts/vectors_for_lang.py`; `tests/test_config_languages.py` fails if it is out of date.

Not covered: aggregate and the rounded variants, and a record. CEL has no exceptions, so a rejected
input becomes the empty string or `0`.

## Run

```
go run .
```

Tested with cel-go (module `cel.dev/cel-go`) v0.33.4, pinned in `go.mod`.

All of it runs with `scripts/check_config_languages.sh cel`.

Maintained by WPTK. MIT license.
