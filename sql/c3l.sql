-- C3L ratings in SQL. Target: SQLite 3.31 or later (generated columns).
-- Kept close to standard SQL. PostgreSQL differences are marked "PostgreSQL:".
--
-- Rules implemented (see spec/c3l.bs):
--   * A score is an integer from 1 to 350. 0 and decimals are invalid.
--   * Bands: Poor 1-70, Fair 71-140, Average 141-210, Good 211-280, Excellent 281-350.
--   * Serialization is "<score>/350", with no leading zeros and no whitespace.
--   * The quarter-star value is score / 350 * 5, rounded half up to a multiple
--     of 0.25 and clamped to 0.25 through 5.00. In whole quarters this is
--     floor((4 * score + 35) / 70), clamped to 1 through 20. All arithmetic is
--     integer arithmetic; there is no ROUND() and no floating point.

CREATE TABLE ratings (
    -- PostgreSQL: use  id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY.
    id    INTEGER PRIMARY KEY,
    title TEXT    NOT NULL CHECK (length(title) > 0),
    -- SQLite: typeof() rejects 267.5 and non-numeric text, which a plain range
    -- check lets through. A value like 267.0 or '267' is converted to the
    -- integer 267 by the column's INTEGER affinity before the check runs.
    -- PostgreSQL: remove the typeof() test (the function does not exist there).
    -- An INTEGER column rounds an inserted 267.5 to 268 instead of refusing it,
    -- so to reject decimals declare the column NUMERIC and use
    -- CHECK (score = trunc(score) AND score BETWEEN 1 AND 350).
    score INTEGER NOT NULL
        CHECK (typeof(score) = 'integer' AND score BETWEEN 1 AND 350),
    -- PostgreSQL: GENERATED ALWAYS AS (...) STORED is accepted unchanged (12+).
    band  TEXT GENERATED ALWAYS AS (
        CASE
            WHEN score <= 70  THEN 'Poor'
            WHEN score <= 140 THEN 'Fair'
            WHEN score <= 210 THEN 'Average'
            WHEN score <= 280 THEN 'Good'
            ELSE 'Excellent'
        END
    ) STORED
);

-- serialized: "267/350".
-- quarters:   the quarter-star value in whole quarters (1 through 20).
-- quarter_stars: the same value as text with two decimals ("3.75"). It is built
--             from integers so that no floating-point value is involved.
-- Integer division: SQLite and PostgreSQL both truncate integer / integer.
-- PostgreSQL: CAST(score AS TEXT) and the || operator work unchanged.
CREATE VIEW ratings_c3l AS
SELECT
    id,
    title,
    score,
    band,
    CAST(score AS TEXT) || '/350' AS serialized,
    quarters,
    CAST(quarters / 4 AS TEXT) || '.' ||
        CASE quarters % 4
            WHEN 0 THEN '00'
            WHEN 1 THEN '25'
            WHEN 2 THEN '50'
            ELSE '75'
        END AS quarter_stars
FROM (
    SELECT
        id,
        title,
        score,
        band,
        CASE
            WHEN (4 * score + 35) / 70 < 1  THEN 1
            WHEN (4 * score + 35) / 70 > 20 THEN 20
            ELSE (4 * score + 35) / 70
        END AS quarters
    FROM ratings
) AS base;
