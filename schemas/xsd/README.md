# C3L in XML Schema 1.0

`c3l.xsd` defines the C3L score, serialization, band, date and a `record` element in the namespace
`https://wptk.github.io/C3L/ns/1.0`. By WPTK, MIT license.

| Type | Definition |
| --- | --- |
| `Score` | `xs:integer`, `minInclusive` 1, `maxInclusive` 350, pattern `[1-9][0-9]{0,2}` |
| `Serialized` | `xs:string`, pattern `([1-9]\|[1-9][0-9]\|[12][0-9]{2}\|3[0-4][0-9]\|350)/350` |
| `Band` | enumeration of Poor, Fair, Average, Good, Excellent |
| `Date` | `xs:date` with pattern `[0-9]{4}-[0-9]{2}-[0-9]{2}` |

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

XSD patterns are implicitly anchored, so they carry no `^` or `$`. The score pattern is there because the
`xs:integer` lexical space also accepts `007` and `+7`.

## Validate

```
xmllint --noout --schema schemas/xsd/c3l.xsd schemas/xsd/examples/valid-full.xml
```

## What XSD 1.0 enforces

The score range and form, the serialization pattern, the band names, the date form, a non-empty title, and the record
structure (children in any order, each at most once). `invalid-score-decimal.xml` fails because `267.5` is not an integer.

It cannot enforce that the band contains the score, or that the serialized form equals the score: both compare two
elements. XSD 1.1 assertions (`xs:assert`) could, but this schema stays on 1.0 for tool support. The `relaxng/` folder
has a Schematron rule for both.

## Examples

`examples/valid-*.xml` must validate; `examples/invalid-*.xml` must not. There is no `invalid-band-mismatch.xml` here:
XSD 1.0 accepts it. It is in `schemas/relaxng/examples/`, where Schematron rejects it.
