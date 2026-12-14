# C3L in SWI-Prolog

`c3l.pl` is a module. The serialization parser is a DCG, `parse//1`, over lists of character codes.
`test_c3l.pl` replays the flat vectors in `impl/_vectors/`.

## Run

From the repository root:

```sh
swipl -q -g main -t halt impl/prolog/test_c3l.pl -- impl/_vectors
```

The last line reads `c3l prolog: replayed 3339 vectors, 0 failed`. The exit status is 1 if any vector
failed and 2 if a vector line has a shape the runner does not know. `scripts/test_impl_vintage.sh prolog`
runs the same command.

## Predicates

| Predicate | Operation |
| --- | --- |
| `valid_score/1`, `json_score/2` | validate. `json_score(+Codes, -Score)` takes the JSON text of a value, so `267.5`, `"267"` and `null` fail. |
| `band/2` | band |
| `parse//1`, `parse/2` | parse. The grammar is `numerator, "/350"`, where the numerator is one to three digits, the first not 0, and at most 350. |
| `serialize/2` | serialize |
| `aggregate/2` | aggregate |
| `from_scale/3` | from_scale, over decimal strings as code lists, a second DCG, `decimal//3`, in integer arithmetic only |
| `half_stars/2`, `quarter_stars/2`, `ten_point/2`, `hundred_point/2` | the four rounded variants, as atoms such as `'3.75'` |

A predicate fails for an input that C3L rejects. Round half up of `A/B` is `(2A + B) // 2B`.

## Not covered

`to_scale` is not implemented in this folder, because it is not part of the set the flat vectors
carry. SWI-Prolog has unbounded integers and rationals, so it could be added without approximation.
