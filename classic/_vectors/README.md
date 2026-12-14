# Flat C3L test vectors

These files are tab-separated copies of `vectors/c3l-vectors.json` for languages that cannot read JSON.
`scripts/vectors_flat_classic.py` writes them and is the only way they change;
`python scripts/vectors_flat_classic.py --check` and `tests/test_classic_vectors.py` fail when they are stale.

Every file is ASCII with LF line ends. One case per line, fields separated by one tab, no header, no
comments. A field is never empty. The expected field of a case that has to fail is `ERR`.

| File | Columns |
| --- | --- |
| `validate.tsv` | `kind`, `value`, `valid` (1 or 0) |
| `band.tsv` | `score`, `band` name |
| `parse.tsv` | `input`, `score` or `ERR` |
| `serialize.tsv` | `kind`, `value`, `text` or `ERR` |
| `aggregate.tsv` | `scores`, `score` or `ERR` |
| `from_scale.tsv` | `value`, `max`, `value_units`, `value_places`, `max_units`, `max_places`, `score` or `ERR` |
| `rounded.tsv` | `score`, `half_steps`, `quarter_steps`, `tenths`, `hundred`, `half_text`, `quarter_text`, `ten_text` |

Field encodings:

* `kind` is `int` when the JSON input is an integer (`value` is its decimal text) and `other` when it is
  anything else (`value` is the JSON text: `267.5`, `"267"`, `null`, `true`, `[]`, `{}`). A language whose
  types cannot hold an `other` value reports those cases as not representable. The expected result is
  always rejection.
* `parse.tsv` `input` is `x` followed by the hex of the UTF-8 bytes of the string, so tabs, newlines,
  spaces and non-ASCII digits survive. `x` alone is the empty string.
* `scores` is a comma-separated list of JSON values (`267,300,141`); `-` is the empty list.
* `from_scale.tsv` keeps the decimal strings in `value` and `max` and gives them again as integers:
  `7.5` on a `10` scale is `75 1 10 0`, meaning 75 with 1 decimal place and 10 with 0. `value_units` and
  `max_units` can be negative. To compute: S/M = (value_units / 10^value_places) / (max_units / 10^max_places),
  so W = max(1, round_half_up(350 * value_units * 10^max_places / (max_units * 10^value_places))).
* `rounded.tsv` gives the four variants as integers and as text. `half_steps` counts 0.5 stars (so 2.5 stars
  is 5) and `quarter_steps` counts 0.25 stars (so 5.00 stars is 20). `tenths` counts 0.1 points on the
  10-point scale. `hundred` is the integer 100-point value. `half_text`, `quarter_text` and `ten_text`
  are the strings of the JSON vectors (`2.5`, `4.25`, `7.6`).

`to_scale` is not in these files; the classic implementations do not cover it.
