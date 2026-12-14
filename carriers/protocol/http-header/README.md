# HTTP header field C3L-Score

Nothing here is registered with IANA or anyone else.

## Rule

`C3L-Score` is an HTTP field whose value is an RFC 8941 Structured Field Item:

```
C3L-Score: 267;band=Good
```

- The bare item is an sf-integer from 1 to 350. Anything else (a Decimal such as `267.5`, a String, a Token, a Boolean,
  a negative number, 0, or a number over 350) is an error.
- The optional parameter `band` is an sf-token holding the band name (`Poor`, `Fair`, `Average`, `Good`, `Excellent`).
  If present it must be the band of the score, with the exact capitalisation of the table above.
- Other parameters are ignored if they are well-formed Structured Field parameters, as RFC 8941 expects.
- As in RFC 8941, a repeated parameter keeps its last value, and leading and trailing spaces of the field value are
  discarded. Senders do not write leading zeros; a receiver using a standard parser cannot see them.
- The field value carries the numerator only. The denominator is always 350 and is not written.
- A recipient that finds an invalid value treats the field as absent.

## Examples

`examples.json` lists valid and invalid values. `check.py` parses each with the `http-sfv` library (RFC 8941
implementation), applies the range and band rule above to the parsed item, and compares the outcome with the
standalone parser `parse_header` in `../c3l_protocols.py`.
