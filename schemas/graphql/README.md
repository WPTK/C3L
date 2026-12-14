# C3L in GraphQL

`c3l.graphql` is GraphQL SDL with a custom scalar `C3LScore`, a string scalar `C3LSerialized`, an enum `Band`, the types
`Rating` and `Aggregate`, and the queries `ratings`, `rating` and `aggregate`. By WPTK, MIT license.

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350. The enum values are
`POOR`, `FAIR`, `AVERAGE`, `GOOD`, `EXCELLENT`, following GraphQL naming.

## The scalar rules

SDL declares a scalar but cannot define its coercion. The rules are in the description of `C3LScore`, and every server
implements them:

- Input, from a variable or a literal: accept only a whole number from 1 to 350. A string, a boolean, a decimal such as
  `267.5`, `0` and `351` are errors.
- Output: serialize an integer from 1 to 350 as an `Int`. Anything else is a server error, never a silently clamped value.

`C3LSerialized` is a string that must match `^([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350$` and equal the
score of the record it belongs to. The band of a rating contains its score. SDL cannot state either.

`scripts/check_schemas_more.py` shows an implementation with `graphql-core`: it attaches the coercion functions to the
scalar and checks that variables 351 and 267.5 are rejected.

## Validate

The SDL builds with `graphql-js` (`buildSchema`) and `graphql-core` (`build_schema`).

## Examples

`examples/*.graphql` are queries. `valid-*` pass GraphQL validation against the schema. `invalid-band.graphql` (an unknown
enum value) and `invalid-unknown-field.graphql` fail with any implementation. `invalid-score-zero`, `invalid-score-351`
and `invalid-score-decimal` fail only once the scalar rules are attached, as `graphql-core` does in the check script;
`graphql-js` without them accepts those three.
