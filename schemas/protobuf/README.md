# C3L in Protocol Buffers

`c3l/v1/c3l.proto` is a proto3 file for the C3L score, the five bands and a rating message. By WPTK, MIT license.

The layout (`c3l/v1/`) and the names (`BAND_UNSPECIFIED = 0`, enum values prefixed with `BAND_`, `c3l.v1` package)
follow the `buf` STANDARD lint rules; `buf.yaml` selects them.

```
buf lint schemas/protobuf
buf build schemas/protobuf
```

## Protobuf cannot enforce the C3L rules

Protocol Buffers has no range, pattern or cross-field constraints. Every rule is a comment that readers and writers
must check in code:

- `score` is a `uint32`; the rule "1 to 350" is a comment. A message with score 0 or 351 encodes and decodes without error.
  Score 0 is also the proto3 default, so treat it as missing.
- `serialized` is a `string`; the pattern `^([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350$` and the rule that it
  equals the score are comments.
- `band` is an enum, so only the five names (and `BAND_UNSPECIFIED`) exist, but it need not contain the score.

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

If you need enforcement at the schema level, an add-on such as protovalidate (field options checked by a runtime
library) can express `uint32 score = 2 [(buf.validate.field).uint32 = {gte: 1, lte: 350}]`. This folder does not use it,
so that the file compiles with plain `protoc`.

## Wire example

Score 267 is field 2, varint: `10 8b 02` (`0x10` is field 2 with wire type 0, `0x8b 0x02` is 267).
`examples/valid-minimal.txtpb` encodes to `0a 10 "Example Book One" 10 8b 02`.

## Examples

`examples/*.txtpb` are text-format messages. Every one is valid; `protoc --encode=c3l.v1.Rating` accepts them.
There are no `invalid-*` examples, because an out-of-range message parses fine.
