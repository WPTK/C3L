# C3L in RELAX NG and Schematron

By WPTK, MIT license. The namespace is `https://wptk.github.io/C3L/ns/1.0`, the same as in `schemas/xsd/`.

- `c3l.rnc`: RELAX NG compact syntax, the source.
- `c3l.rng`: the XML syntax, generated from `c3l.rnc` with `trang c3l.rnc c3l.rng`. CI regenerates it and fails on any
  difference, so the two stay equivalent.
- `c3l.sch`: ISO Schematron rules for what a grammar cannot say: the band contains the score, and the serialized form
  equals the score.

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

## Validate

```
jing schemas/relaxng/c3l.rng schemas/relaxng/examples/valid-full.xml
jing -c schemas/relaxng/c3l.rnc schemas/relaxng/examples/valid-full.xml
```

The Schematron file is run with any ISO Schematron implementation. `scripts/check_schemas_more.py` uses
`lxml.isoschematron`.

## What each enforces

| Rule | RELAX NG | Schematron |
| --- | --- | --- |
| Score is an integer 1 to 350, no leading zero | yes (XSD datatypes `minInclusive`, `maxInclusive`, `pattern`) | |
| Serialized matches `N/350` | yes (pattern) | |
| Band is one of five names | yes | |
| Title present and non-empty, record structure | yes | |
| Band contains the score | no | yes (`band-agrees-with-score`) |
| Serialized equals the score | no | yes (`serialized-equals-score`) |

The XSD datatype library is used for `integer`, `string` and `date`. Validators without it (some non-Java
implementations) cannot check the ranges.

## Examples

`examples/valid-*.xml` must pass both the grammar and Schematron. `examples/invalid-*.xml` must fail at least one.
`invalid-band-mismatch.xml` and `invalid-serialized-mismatch.xml` pass the grammar and fail only Schematron.
