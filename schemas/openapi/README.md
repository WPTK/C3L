# C3L in OpenAPI 3.1

`c3l-ratings.yaml` describes a small read-only ratings API. By WPTK, MIT license. The host is a placeholder.

| Operation | Path | Result |
| --- | --- | --- |
| `listRatings` | `GET /ratings` | page of ratings; filters `band`, `minScore`, `maxScore`, `limit`, `offset` |
| `getRating` | `GET /ratings/{id}` | one rating, or 404 |
| `aggregateRatings` | `GET /ratings/aggregate` | mean score rounded half up, count, serialized form and band |

The constraints are reused through `$ref`:

- `Score`: `type: integer`, `minimum: 1`, `maximum: 350`. Also the type of the `minScore` and `maxScore` parameters.
- `Serialized`: `pattern: "^([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350$"`.
- `Band`: enum of Poor, Fair, Average, Good, Excellent.
- `Rating`: the record. `if`/`then` rules tie each band to its score range, as in `schema/c3l-record.schema.json`.

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

OpenAPI 3.1 schemas are JSON Schema 2020-12, so the `Rating` schema can be used with any 2020-12 validator.
A schema cannot require `serialized` to equal `score`; the server checks that.

## Validate

```
openapi-spec-validator schemas/openapi/c3l-ratings.yaml
npx @redocly/cli lint schemas/openapi/c3l-ratings.yaml
```

## Examples

`examples/*.json` are `Rating` bodies. `scripts/check_schemas_more.py` validates them against `#/components/schemas/Rating`
with `jsonschema`: every `valid-*` passes and every `invalid-*` fails, including the band mismatch.
