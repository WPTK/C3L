"""Check scripts/ratings_stats.py and the committed paper/stats.json.

The committed JSON must be exactly what the script produces from the sample
CSV, and every statistic in it is recomputed here with a different method
(the statistics module and plain loops) and compared.
"""

import csv
import importlib.util
import json
import math
import statistics
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "paper" / "sample-ratings.csv"
STATS = ROOT / "paper" / "stats-sample.json"
REAL = ROOT / "paper" / "stats.json"
SCRIPT = ROOT / "scripts" / "ratings_stats.py"

spec = importlib.util.spec_from_file_location("ratings_stats", SCRIPT)
ratings_stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ratings_stats)


@pytest.fixture(scope="module")
def rows():
    with SAMPLE.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(scope="module")
def scores(rows):
    return [int(r["C3L Rating"]) for r in rows if r["C3L Rating"]]


@pytest.fixture(scope="module")
def committed():
    return json.loads(STATS.read_text(encoding="utf-8"))


def half_up(x):
    return math.floor(Fraction(x) + Fraction(1, 2))


def test_sample_csv_shape(rows):
    assert list(rows[0]) == [
        "Title",
        "Authors",
        "Read Status",
        "Dates Read",
        "Star Rating",
        "Review",
        "C3L Rating",
    ]
    assert 35 <= len(rows) <= 45
    assert all(r["Authors"].startswith("Sample Author ") for r in rows)
    assert all(c3l.is_valid(int(r["C3L Rating"])) for r in rows if r["C3L Rating"])


def test_committed_json_is_regenerated_exactly(tmp_path):
    out = tmp_path / "stats.json"
    assert ratings_stats.main([str(SAMPLE), "--sample", "--output", str(out)]) == 0
    assert out.read_bytes().replace(b"\r\n", b"\n") == STATS.read_bytes().replace(b"\r\n", b"\n")


def test_source_flag(tmp_path):
    out = tmp_path / "real.json"
    ratings_stats.main([str(SAMPLE), "--output", str(out)])
    assert json.loads(out.read_text(encoding="utf-8"))["source"] == "ratings"
    ratings_stats.main([str(SAMPLE), "--sample", "--output", str(out)])
    assert json.loads(out.read_text(encoding="utf-8"))["source"] == "sample"


def test_committed_source_is_sample(committed):
    assert committed["source"] == "sample"


def test_counts(committed, rows, scores):
    assert committed["rows"] == len(rows)
    assert committed["count_rated"] == len(scores)
    assert 0 < len(scores) < len(rows)  # the sample has unrated rows too


def test_mean_median_min_max(committed, scores):
    assert committed["mean"] == half_up(Fraction(sum(scores), len(scores)))
    assert committed["median"] == half_up(Fraction(statistics.median(scores)))
    assert committed["min"] == min(scores)
    assert committed["max"] == max(scores)
    assert c3l.is_valid(committed["mean"]) and c3l.is_valid(committed["median"])


def test_standard_deviation(committed, scores):
    exact = statistics.stdev(scores)
    assert committed["standard_deviation"] == math.floor(exact + 0.5)
    assert isinstance(committed["standard_deviation"], int)


def test_bands(committed, scores):
    bands = committed["bands"]
    assert [b["band"] for b in bands] == list(c3l.BANDS)
    for b in bands:
        assert (b["low"], b["high"]) == c3l.band_range(b["band"])
        count = sum(1 for s in scores if c3l.band(s) == b["band"])
        assert b["count"] == count
        assert b["share_percent"] == c3l.to_fixed(Fraction(100 * count, len(scores)), 1)
    assert sum(b["count"] for b in bands) == len(scores)


def test_histogram(committed, scores):
    hist = committed["histogram"]
    assert len(hist) == 35
    assert committed["histogram_bin_width"] == 10
    for i, b in enumerate(hist):
        assert (b["low"], b["high"]) == (10 * i + 1, 10 * i + 10)
        assert b["count"] == sum(1 for s in scores if b["low"] <= s <= b["high"])
    assert sum(b["count"] for b in hist) == len(scores)


def test_star_agreement(committed, rows):
    compared = matched = 0
    for r in rows:
        if r["C3L Rating"] and r["Star Rating"]:
            compared += 1
            if Fraction(r["Star Rating"]) == c3l.quarter_stars(int(r["C3L Rating"])):
                matched += 1
    agreement = committed["star_agreement"]
    assert agreement["compared"] == compared
    assert agreement["matched"] == matched
    assert agreement["rate_percent"] == c3l.to_fixed(Fraction(100 * matched, compared), 1)


def test_serialized_scores_are_accepted(tmp_path):
    path = tmp_path / "r.csv"
    path.write_text(
        "Title,Authors,Read Status,Dates Read,Star Rating,Review,C3L Rating\n"
        "A,Sample Author 1,read,,3.75,,267/350\n"
        "B,Sample Author 2,read,,,,280\n"
        "C,Sample Author 3,to-read,,,,\n",
        encoding="utf-8",
    )
    out = tmp_path / "s.json"
    ratings_stats.main([str(path), "--output", str(out)])
    data = json.loads(out.read_text(encoding="utf-8"))
    assert (data["count_rated"], data["mean"], data["median"]) == (2, 274, 274)
    assert data["star_agreement"] == {"compared": 1, "matched": 1, "rate_percent": "100.0"}


@pytest.mark.parametrize("bad", ["0", "351", "2.5", "abc", "267/100", "0267/350"])
def test_bad_rating_is_an_error(tmp_path, bad):
    path = tmp_path / "bad.csv"
    path.write_text(
        "Title,Authors,Read Status,Dates Read,Star Rating,Review,C3L Rating\n"
        f"A,Sample Author 1,read,,,,{bad}\n",
        encoding="utf-8",
    )
    with pytest.raises(SystemExit):
        ratings_stats.main([str(path), "--output", str(tmp_path / "x.json")])


def test_wrong_columns_are_an_error(tmp_path):
    path = tmp_path / "cols.csv"
    path.write_text("Title,C3L Rating\nA,100\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        ratings_stats.main([str(path), "--output", str(tmp_path / "x.json")])


# --- the real statistics -----------------------------------------------------
# paper/stats.json is generated from a private ratings export, so it cannot be
# regenerated here. These tests check that it is the real one and that it is
# internally consistent. It holds aggregates only: no titles, authors or reviews.


@pytest.fixture(scope="module")
def real():
    return json.loads(REAL.read_text(encoding="utf-8"))


def test_real_stats_are_not_the_sample(real):
    assert real["source"] == "ratings"


def test_real_stats_hold_aggregates_only(real):
    assert set(real) == set(json.loads(STATS.read_text(encoding="utf-8")))
    text = REAL.read_text(encoding="utf-8")
    for column in ("Title", "Authors", "Review"):
        assert column not in text


def test_real_stats_are_consistent(real):
    count = real["count_rated"]
    assert 0 < count <= real["rows"]
    for key in ("mean", "median", "min", "max"):
        assert c3l.is_valid(real[key])
    assert real["min"] <= real["median"] <= real["max"]
    assert real["min"] <= real["mean"] <= real["max"]
    assert [b["band"] for b in real["bands"]] == list(c3l.BANDS)
    assert [(b["low"], b["high"]) for b in real["bands"]] == [c3l.band_range(n) for n in c3l.BANDS]
    assert sum(b["count"] for b in real["bands"]) == count
    assert sum(b["count"] for b in real["histogram"]) == count
    for b in real["bands"]:
        assert b["share_percent"] == c3l.to_fixed(Fraction(100 * b["count"], count), 1)
    agreement = real["star_agreement"]
    assert agreement["matched"] <= agreement["compared"] <= count
    assert agreement["rate_percent"] == c3l.to_fixed(
        Fraction(100 * agreement["matched"], agreement["compared"]), 1
    )
