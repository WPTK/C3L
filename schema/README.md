# schema

JSON Schema (draft 2020-12) for a C3L record.

- `c3l-record.schema.json` is the schema. A record has a required `title` and `score` (integer, 1 to 350). It may also have `serialized` (exactly `N/350`, no leading zeros, no whitespace), `band` (one of Poor, Fair, Average, Good, Excellent), `authors`, `dates` (`YYYY-MM-DD` strings) and `review`. When `band` is present, `score` must fall inside that band's range. Unknown properties are rejected.
- `examples/valid-*.json` validate. `examples/invalid-*.json` fail, each for one reason named in the file name.

The schema cannot require `serialized` to equal `score`; check that in code with `c3l.parse`.

Validate a record with any draft 2020-12 validator, for example with the `jsonschema` package:

```python
import json
from jsonschema import Draft202012Validator

schema = json.load(open("schema/c3l-record.schema.json"))
Draft202012Validator(schema).validate(json.load(open("schema/examples/valid-full.json")))
```

`tests/test_schema.py` checks every example by hand with `c3l`, and also with `jsonschema` when it is installed.
