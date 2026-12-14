"""Tests for sql/c3l.sql, loaded into in-memory SQLite."""

import sqlite3
from pathlib import Path

import pytest

import c3l

SQL = (Path(__file__).resolve().parent.parent / "sql" / "c3l.sql").read_text(encoding="utf-8")

pytestmark = pytest.mark.skipif(
    sqlite3.sqlite_version_info < (3, 31, 0), reason="generated columns need SQLite 3.31"
)


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SQL)
    yield conn
    conn.close()


@pytest.fixture
def full(db):
    db.executemany(
        "INSERT INTO ratings (id, title, score) VALUES (?, ?, ?)",
        [(n, f"t{n}", n) for n in range(1, 351)],
    )
    return db


def test_all_350_scores(full):
    rows = full.execute(
        "SELECT score, band, serialized, quarter_stars FROM ratings_c3l ORDER BY score"
    ).fetchall()
    assert len(rows) == 350
    for score, band, serialized, quarter_stars in rows:
        assert band == c3l.band(score), score
        assert serialized == c3l.serialize(score), score
        assert quarter_stars == c3l.to_fixed(c3l.quarter_stars(score), 2), score


def test_quarters_column_is_whole_quarters(full):
    for score, quarters in full.execute("SELECT score, quarters FROM ratings_c3l"):
        assert quarters == c3l.quarter_stars(score) * 4
        assert isinstance(quarters, int)


def test_band_boundaries(full):
    cases = {1: "Poor", 70: "Poor", 71: "Fair", 140: "Fair", 141: "Average", 210: "Average",
             211: "Good", 280: "Good", 281: "Excellent", 350: "Excellent"}
    for score, name in cases.items():
        assert full.execute("SELECT band FROM ratings WHERE score = ?", (score,)).fetchone() == (name,)


def test_half_up_quarter_stars(full):
    # 9/350*5 = 0.1286 -> 0.25 (clamp); 44 -> 0.6286 -> 0.75; 350 -> 5.00
    got = dict(full.execute("SELECT score, quarter_stars FROM ratings_c3l WHERE score IN (1, 9, 44, 267, 350)"))
    assert got == {1: "0.25", 9: "0.25", 44: "0.75", 267: "3.75", 350: "5.00"}


@pytest.mark.parametrize("bad", [0, 351, None, 267.5, -1, "abc", 10**6])
def test_invalid_scores_are_rejected(db, bad):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO ratings (title, score) VALUES ('t', ?)", (bad,))


def test_update_to_invalid_score_is_rejected(db):
    db.execute("INSERT INTO ratings (title, score) VALUES ('t', 10)")
    for bad in (0, 351, 267.5):
        with pytest.raises(sqlite3.IntegrityError):
            db.execute("UPDATE ratings SET score = ?", (bad,))


def test_band_cannot_be_written(db):
    with pytest.raises(sqlite3.OperationalError):
        db.execute("INSERT INTO ratings (title, score, band) VALUES ('t', 10, 'Excellent')")


def test_empty_title_is_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO ratings (title, score) VALUES ('', 10)")


def test_sql_avoids_round_and_floating_point():
    code = "\n".join(line.split("--")[0] for line in SQL.splitlines()).upper()
    assert "ROUND" not in code
    assert "REAL" not in code and "FLOAT" not in code and "CAST(SCORE AS NUMERIC" not in code
