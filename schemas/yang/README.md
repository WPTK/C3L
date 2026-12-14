# C3L in YANG 1.1

`c3l-rating.yang` is a YANG 1.1 module (RFC 7950) for C3L ratings. By WPTK, MIT license. Namespace
`https://wptk.github.io/C3L/yang/c3l-rating`.

| Item | Definition |
| --- | --- |
| `c3l-score` | `uint16` with `range "1..350"` |
| `c3l-serialized` | `string` with `pattern '([1-9]\|[1-9][0-9]\|[12][0-9]{2}\|3[0-4][0-9]\|350)/350'` |
| `c3l-band` | `enumeration` of Poor, Fair, Average, Good, Excellent |
| `ratings` | container holding a `list rating` keyed by a local `id` |

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

YANG patterns are implicitly anchored. The list key `id` is not part of a C3L record; a list needs a key and a title
need not be unique.

## What YANG enforces

Everything, in YANG 1.1. The typedefs enforce the score range and the serialization pattern. Two `must` statements
(XPath) enforce that the serialized form equals `score/350` and that the band contains the score. YANG instance
validators evaluate `must`, so no code is needed.

## Validate

```
pyang --strict --lint schemas/yang/c3l-rating.yang
pyang -f tree schemas/yang/c3l-rating.yang
```

## Examples

`examples/*.json` are RFC 7951 JSON instance data. They are checked with `yangson`, which loads the module through
`yang-library.json` (a minimal YANG library file that yangson requires; not part of the C3L model).
`valid-*` must validate and `invalid-*` must not. Where an invalid example breaks more than one rule, yangson reports
the first (a `must` before the pattern), which is why the serialization examples fail on the equals-the-score rule.
