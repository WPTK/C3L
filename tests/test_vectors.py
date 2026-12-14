"""Check vectors/c3l-vectors.json: it is up to date, and c3l passes every vector."""

import importlib.util
import json
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
VECTORS = ROOT / "vectors" / "c3l-vectors.json"


def _load_generator():
    path = ROOT / "scripts" / "generate_vectors.py"
    spec = importlib.util.spec_from_file_location("generate_vectors", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_committed():
    # Compare as text with LF line ends, so a Windows checkout with CRLF still matches.
    return VECTORS.read_bytes().decode("utf-8").replace("\r\n", "\n")


DATA = json.loads(_read_committed())


def test_committed_file_is_up_to_date():
    assert _read_committed() == _load_generator().generate()


def test_file_is_ascii_json():
    _read_committed().encode("ascii")
    assert DATA["format"] == 1


def test_coverage():
    assert [c["score"] for c in DATA["band"]] == list(range(1, 351))
    assert [c["score"] for c in DATA["rounded"]] == list(range(1, 351))
    assert sum(1 for c in DATA["parse"] if "score" in c) == 350
    assert sum(1 for c in DATA["serialize"] if "text" in c) == 350
    for maximum in ("5", "10", "100", "4", "3"):
        scores = [c["score"] for c in DATA["to_scale"] if c["max"] == maximum and "exact" in c]
        assert scores == list(range(1, 351))
    # Every adjacent pair, so every mean that lands exactly on .5 between neighbours.
    pairs = {tuple(c["scores"]) for c in DATA["aggregate"] if len(c["scores"]) == 2}
    assert {(n, n + 1) for n in range(1, 350)} <= pairs
    # Every parse reject case in tests/test_c3l.py is also a vector.
    rejects = {c["input"] for c in DATA["parse"] if c.get("error")}
    source = (ROOT / "tests" / "test_c3l.py").read_text(encoding="utf-8")
    assert "test_parse_rejects" in source
    for text in (
        "0/350", "0267/350", "351/350", "267/5", "267/0350", "267/350.0", "267", "267/",
        "/350", "", "267/350/350", " 267/350", "267/350 ", "267/350\n", "267 / 350",
        "+267/350", "-267/350", "267.0/350", "2e2/350", "٢٦٧/350",
        "２６７/350", "267⁄350", "CCLXVII/CCCL",
    ):
        assert text in rejects


def _expect(case, func):
    if case.get("error"):
        with pytest.raises(c3l.C3LError):
            func()
        return None
    return func()


@pytest.mark.parametrize("case", DATA["validate"])
def test_validate(case):
    assert c3l.is_valid(case["input"]) is case["valid"]
    if case["valid"]:
        assert c3l.validate(case["input"]) == case["input"]
    else:
        with pytest.raises(c3l.C3LError):
            c3l.validate(case["input"])


def test_band():
    for case in DATA["band"]:
        assert c3l.band(case["score"]) == case["band"]


def test_parse():
    for case in DATA["parse"]:
        result = _expect(case, lambda: c3l.parse(case["input"]))
        if "score" in case:
            assert result == case["score"]


def test_serialize():
    for case in DATA["serialize"]:
        result = _expect(case, lambda: c3l.serialize(case["score"]))
        if "text" in case:
            assert result == case["text"]


def test_aggregate():
    for case in DATA["aggregate"]:
        result = _expect(case, lambda: c3l.aggregate(case["scores"]))
        if "score" in case:
            assert result == case["score"], case


def test_to_scale():
    for case in DATA["to_scale"]:
        result = _expect(case, lambda: c3l.to_scale(case["score"], case["max"]))
        if "exact" in case:
            assert result == Fraction(case["exact"]), case
            assert f"{result.numerator}/{result.denominator}" == case["exact"]
            assert c3l.to_fixed(result, 2) == case["fixed2"], case


def test_from_scale():
    for case in DATA["from_scale"]:
        result = _expect(case, lambda: c3l.from_scale(case["value"], case["max"]))
        if "score" in case:
            assert result == case["score"], case


def test_rounded():
    for case in DATA["rounded"]:
        w = case["score"]
        assert c3l.to_fixed(c3l.half_stars(w), 1) == case["half_stars"]
        assert c3l.to_fixed(c3l.quarter_stars(w), 2) == case["quarter_stars"]
        assert c3l.to_fixed(c3l.ten_point(w), 1) == case["ten_point"]
        assert str(c3l.hundred_point(w)) == case["hundred_point"]
