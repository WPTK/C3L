"""Tests for scripts/c3l_jsonld.py and the committed examples in jsonld/."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "c3l_jsonld.py"
JSONLD = ROOT / "jsonld"

_spec = importlib.util.spec_from_file_location("c3l_jsonld", SCRIPT)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def text(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def test_review_example_equals_script_output():
    path = JSONLD / "review.json"
    assert json.loads(text(path)) == mod.example_review()
    assert text(path) == mod.dumps(mod.example_review())


def test_aggregate_example_equals_script_output():
    path = JSONLD / "aggregate-rating.json"
    assert json.loads(text(path)) == mod.example_aggregate_rating()
    assert text(path) == mod.dumps(mod.example_aggregate_rating())


def test_review_example_values():
    doc = json.loads(text(JSONLD / "review.json"))
    assert doc["@type"] == "Review"
    assert doc["reviewRating"] == {
        "@type": "Rating",
        "ratingValue": 267,
        "bestRating": 350,
        "worstRating": 1,
    }


def test_aggregate_example_uses_c3l_aggregate():
    doc = json.loads(text(JSONLD / "aggregate-rating.json"))["aggregateRating"]
    assert doc["@type"] == "AggregateRating"
    assert doc["ratingValue"] == c3l.aggregate([267, 300, 250]) == 272
    assert doc["ratingCount"] == 3


@pytest.mark.parametrize("name", ["review.json", "aggregate-rating.json"])
def test_numbers_are_valid_scores(name):
    doc = json.loads(text(JSONLD / name))
    node = doc.get("reviewRating") or doc["aggregateRating"]
    for key in ("ratingValue", "bestRating", "worstRating"):
        assert type(node[key]) is int
        assert c3l.is_valid(node[key])
    assert node["bestRating"] == 350
    assert node["worstRating"] == 1
    assert node["worstRating"] <= node["ratingValue"] <= node["bestRating"]


@pytest.mark.parametrize("score", [0, 351, 267.5, "267", True, None])
def test_invalid_scores_are_rejected(score):
    with pytest.raises(c3l.C3LError):
        mod.review(score, "T")


def test_aggregate_rounds_half_up_to_a_whole_number():
    # mean of 1 and 2 is 1.5, which rounds half up to 2 (never to even)
    value = mod.aggregate_rating([1, 2], "T")["aggregateRating"]["ratingValue"]
    assert value == 2 and type(value) is int


def test_aggregate_of_nothing_is_rejected():
    with pytest.raises(c3l.C3LError):
        mod.aggregate_rating([], "T")


def test_optional_fields_are_left_out():
    doc = mod.review(10, "T")
    assert "author" not in doc and "reviewBody" not in doc


def run(*args):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env
    )


def test_cli_matches_committed_example():
    proc = run(
        "review", "267", "--title", "Example Book One",
        "--author", "Example Reviewer", "--body", "Invented example review.",
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout) == json.loads(text(JSONLD / "review.json"))
    proc = run("aggregate", "267", "300", "250", "--title", "Example Book One")
    assert json.loads(proc.stdout) == json.loads(text(JSONLD / "aggregate-rating.json"))


def test_cli_rejects_invalid_score():
    proc = run("review", "351", "--title", "T")
    assert proc.returncode == 1
    assert "error:" in proc.stderr
