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

## ratings_stats.py

Reads a ratings CSV and writes summary statistics as JSON for the paper:

```
python scripts/ratings_stats.py paper/sample-ratings.csv --sample --output paper/stats.json
```

## build_ecmarkup_typst.sh

`build_ecmarkup_typst.sh <output-dir>` builds `ecmarkup/spec.emu` into `<output-dir>/ecmarkup/index.html`
and `paper/c3l.typ` into `<output-dir>/paper/c3l.pdf`, failing on warnings. It installs nothing: it needs
`ecmarkup` (`npm install -g ecmarkup`) and `typst` on `PATH`, or the `ECMARKUP` and `TYPST` variables set to
the commands to run.
