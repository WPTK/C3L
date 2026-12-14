# C3L in Schematron

`c3l.sch`, ISO Schematron, for an XML rating document in the namespace
`https://wptk.github.io/C3L/schematron/`: a `rating` element with `title`, `score`, optional
`serialized` and `band`, any number of `author` and `date`, and an optional `review`.

Enforced: the score is one to three digits, no leading zero, from 1 to 350; the serialized form is
`N/350` with the same rules for N and equals the score; the band is one of the five names and agrees
with the score (Poor 1-70, Fair 71-140, Average 141-210, Good 211-280, Excellent 281-350); one
non-empty title; authors not empty; dates are `YYYY-MM-DD`; no other elements. The rules use
XPath 1.0 string functions, because the query binding has no regular expressions.

Not covered: functions such as aggregate or rounding.

## Run

```
pip install lxml
python validate.py
```

Tested with lxml 6.2.1 (its `isoschematron` module, an XSLT implementation of ISO Schematron).
`validate.py` expects each `valid-*` file to pass and each `invalid-*` file to fail.

| File | Result |
| --- | --- |
| `examples/invalid-band-mismatch.xml` | rejected |
| `examples/invalid-missing-title.xml` | rejected |
| `examples/invalid-score-351.xml` | rejected |
| `examples/invalid-score-decimal.xml` | rejected |
| `examples/invalid-score-zero.xml` | rejected |
| `examples/invalid-serialized-denominator.xml` | rejected |
| `examples/invalid-serialized-leading-zero.xml` | rejected |
| `examples/valid-band-edge.xml` | accepted |
| `examples/valid-full.xml` | accepted |
| `examples/valid-minimal.xml` | accepted |

All of it runs with `scripts/check_config_languages.sh schematron`.

Maintained by WPTK. MIT license.
