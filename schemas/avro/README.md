# C3L in Avro

`c3l.avsc` (JSON schema) and `c3l.avdl` (IDL) define a `Rating` record and a `Band` enum in the namespace
`io.github.wptk.c3l`. By WPTK, MIT license. The two describe the same record: CI compiles the IDL with `avro-tools
idl2schemata` and compares its parsing canonical form with the `.avsc`.

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

## Avro cannot enforce the C3L rules

Avro has no range, pattern or cross-field constraints. The ranges are documentation only:

- `score` is an `int`; "1 to 350" is in its `doc`. A record with score 0 or 351 serializes and parses without error.
- `serialized` is `["null", "string"]`; the pattern `^([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350$` and the
  rule that it equals the score are in its `doc`.
- `band` is an enum union with null, so only the five names exist, but it need not contain the score.

What Avro does enforce: the field types (a decimal score is rejected because `267.5` is not an `int`), the required
`title` and `score`, and the five band names.

## Validate

```
java -jar avro-tools.jar idl2schemata schemas/avro/c3l.avdl out/
python -c "import json, fastavro; fastavro.parse_schema(json.load(open('schemas/avro/c3l.avsc')))"
```

## Examples

`examples/*.json` are plain JSON records (not the Avro JSON encoding, which wraps union values). `fastavro.validate`
accepts every `valid-*` and rejects every `invalid-*`. The invalid examples are only those Avro can detect: a missing
title and a decimal score. A score of 0 or 351 is not an example here because Avro accepts it.
