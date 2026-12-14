# sql

`c3l.sql` defines C3L storage for SQLite 3.31 or later, written close to standard SQL.

- Table `ratings(id, title, score, band)`. `score` has CHECK constraints: it must be an integer from 1 to 350, so 0, 351, NULL and decimals such as 267.5 are rejected. `band` is a stored generated column computed from `score`, so it cannot be written and cannot disagree.
- View `ratings_c3l` adds `serialized` (`267/350`), `quarters` (the quarter-star value in whole quarters, 1 to 20) and `quarter_stars` (the same value as text with two decimals, `3.75`).

The quarter-star value is `floor((4 * score + 35) / 70)` clamped to 1 through 20, which is the spec's round-half-up rule in integer arithmetic. There is no `ROUND()` and no floating point.

Load it:

```
sqlite3 ratings.db < sql/c3l.sql
```

Comments in the file list the PostgreSQL differences (no `typeof()`, identity column syntax, how to reject decimals). `tests/test_sql.py` loads the file into in-memory SQLite and compares all 350 scores with the `c3l` package.
