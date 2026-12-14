# C3L in ASN.1

`c3l.asn` is an ASN.1 module (ITU-T X.680) for the C3L score, its serialization, the five bands and a rating record.
By WPTK, MIT license.

| Type | Definition |
| --- | --- |
| `C3LScore` | `INTEGER (1..350)` |
| `C3LSerialized` | `IA5String (FROM ("0".."9" \| "/") ^ SIZE (5..7))` |
| `C3LBand` | `ENUMERATED { poor, fair, average, good, excellent }` |
| `C3LRecord` | `SEQUENCE` of title, score and the optional serialized form, band, authors, dates and review |

Bands: Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280, Excellent 281 to 350.

## What ASN.1 enforces

- The score range 1 to 350 (a value constraint). PER encodes it in the fewest bits that hold 350 distinct values.
- The record shape: required title and score, optional fields, the five band names.
- For the serialized form: only digits and `/`, and a length of 5 to 7 characters.

It cannot enforce, without the `PATTERN` constraint that few tools implement: the exact serialization pattern
`^([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350$`, so `"7/351"` and `"007/350"` pass the schema. It also cannot
state that the band contains the score, or that the serialized form equals the score. Check those in code.

## Encoding examples: 267

Produced by `asn1tools` 0.169.0 from `c3l.asn`:

| Rules | Bytes for `C3LScore` 267 | Meaning |
| --- | --- | --- |
| DER | `02 02 01 0b` | tag 2 (INTEGER), length 2, value 0x010b |
| UPER | `85 00` | 267 - 1 = 266 in 9 bits (`100001010`), padded to a whole octet |

1 encodes as `02 01 01` in DER and `00 00` in UPER. 350 encodes as `02 02 01 5e` and `ae 80`.

```python
import asn1tools
der = asn1tools.compile_files("c3l.asn", "der")
uper = asn1tools.compile_files("c3l.asn", "uper")
der.encode("C3LScore", 267).hex()    # '0202010b'
uper.encode("C3LScore", 267).hex()   # '8500'
der.encode("C3LScore", 351, check_constraints=True)   # raises: expected an integer between 1 and 350
```

`asn1tools` checks constraints on encoding only when asked with `check_constraints=True`. Without it, 0 and 351 encode
without error under DER, and under UPER 351 still fits the 9-bit field.

## Examples

`examples/` holds JSON Encoding Rules (JER) instances of `C3LRecord`. `valid-*` must encode and decode with
constraint checking, `invalid-*` must be rejected. Run all of them with `scripts/check_schemas_more.sh` from the
repository root.
