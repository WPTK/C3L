"""Check classic/_vectors/: the tab-separated files are current and agree with the JSON vectors."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLAT = ROOT / "classic" / "_vectors"


def _load_generator():
    path = ROOT / "scripts" / "vectors_flat_classic.py"
    spec = importlib.util.spec_from_file_location("vectors_flat_classic", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_files_are_up_to_date():
    expected = _load_generator().generate()
    assert sorted(p.name for p in FLAT.glob("*.tsv")) == sorted(expected)
    for name, text in expected.items():
        committed = (FLAT / name).read_bytes().decode("utf-8").replace("\r\n", "\n")
        assert committed == text, name


def test_case_counts_match_json():
    data = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_bytes().decode("utf-8"))
    for key in ("validate", "band", "parse", "serialize", "aggregate", "from_scale", "rounded"):
        lines = (FLAT / f"{key}.tsv").read_bytes().decode("utf-8").splitlines()
        assert len(lines) == len(data[key]), key


def test_files_are_ascii_with_fixed_columns():
    columns = {
        "validate": 3, "band": 2, "parse": 2, "serialize": 3,
        "aggregate": 2, "from_scale": 7, "rounded": 8,
    }
    for key, count in columns.items():
        text = (FLAT / f"{key}.tsv").read_bytes().decode("ascii")
        for line in text.split("\n")[:-1]:
            assert len(line.split("\t")) == count, (key, line)
