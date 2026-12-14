# Flat test vectors

These files are generated from `vectors/c3l-vectors.json` by `scripts/vectors_flat.py`. They are never
edited by hand. `tests/test_vectors_flat.py` fails when they are out of date. Run
`python scripts/vectors_flat.py` to rewrite them.

Every file is ASCII with LF line ends. One case per line, fields separated by one tab. There are no
header lines and no comments. A field can be empty. Expected failure is the text `ERR`. Only
`to_scale` is not written, because no implementation under `impl/` that uses these files covers it.

| File | Fields | Meaning |
| --- | --- | --- |
| `validate.tsv` | `json`, `valid` | `json` is the JSON text of the input (`267`, `267.5`, `"267"`, `null`, `true`, `[]`, `{}`). `valid` is `1` or `0`. A value is valid only if its text is a JSON integer in 1 to 350. |
| `band.tsv` | `score`, `band` | All 350 scores. |
| `parse.tsv` | `hex`, `result`, `shown` | `hex` is the input string as lowercase hexadecimal UTF-8 bytes (empty for the empty string), so that tabs, newlines and non-ASCII characters survive. `result` is the score or `ERR`. `shown` is the same input as a JSON string, for readers; programs ignore it. |
| `serialize.tsv` | `json`, `result` | `json` is the JSON text of the score. `result` is the text such as `267/350`, or `ERR`. |
| `aggregate.tsv` | `list`, `result` | `list` is the JSON text of each element, joined by commas (empty for the empty list). `result` is the score or `ERR`. |
| `from_scale.tsv` | `value`, `max`, `result` | Both inputs are decimal strings. `result` is the score or `ERR`. |
| `rounded.tsv` | `score`, `half_stars`, `quarter_stars`, `ten_point`, `hundred_point` | All 350 scores, as the strings in `vectors/README.md`. |

The longest line is the aggregate of all 350 scores, about 1300 characters.
