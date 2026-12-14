# scripts

Command-line tools. Each uses only the Python standard library and the `c3l` package in `src/`. Install it with `pip install -e .` from the repository root, or run with `PYTHONPATH=src`.

## validate_ratings.py

Checks a `ratings.csv` file whose header is exactly `Title, Authors, Read Status, Dates Read, Star Rating, Review, C3L Rating`.

```
PYTHONPATH=src python scripts/validate_ratings.py ratings.csv [--json]
```

It reports, with row number and title: invalid scores (0, 351, negatives, decimals, non-numeric text), bad formatting (leading zeros, whitespace, a denominator other than 350, missing or extra columns), and a Star Rating that differs from `c3l.quarter_stars(score)` (the expected value is printed). Rows with an empty C3L Rating are skipped and counted. The C3L Rating may be `267` or `267/350`. The full rules are in the script's docstring.

Exit status: 0 clean, 1 problems found, 2 unreadable input. `tests/fixtures/ratings-sample.csv` is a synthetic file that triggers every check.

## c3l_jsonld.py

Builds Schema.org JSON-LD for a C3L score. See `jsonld/README.md`.
