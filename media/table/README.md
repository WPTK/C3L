# Lookup table and regular expression

- `c3l-table.csv`: all 350 scores with serialization, band, half stars, quarter stars,
  10-point and 100-point values, rounded as the spec says (round half up).
- `c3l-regex.txt`: one regular expression that matches exactly the valid serializations,
  `1/350` to `350/350`, and nothing else.

Regenerate: `python media/table/generate.py`. Check committed files: `--check`.

## The expression

    ^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$

It uses only groups, alternation and ranges, so it means the same in POSIX extended regular
expressions and in ECMAScript. In Python, `$` also matches before a final line feed, so use
`\Z` there.

## Checks

    python media/table/check.py python
    python media/table/check.py grep
    python media/table/check.py node

Each runs every parse vector in `vectors/c3l-vectors.json` through the expression. The grep
check cannot send inputs that contain a line break, because grep reads lines; the Python and
Node checks do. The Python check also compares the CSV with the rounded and band vectors.

A match proves the text has the form of a valid serialization. It does not read a score; use
the parser for that.
