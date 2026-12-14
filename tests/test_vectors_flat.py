"""Check impl/_vectors/*.tsv: the files are current and agree with the JSON vectors."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "impl" / "_vectors"


def _generator():
    path = ROOT / "scripts" / "vectors_flat.py"
    spec = importlib.util.spec_from_file_location("vectors_flat", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FILES = _generator().generate()


def _read(name):
    # Compare as text with LF line ends, so a Windows checkout with CRLF still matches.
    return (OUTPUT / name).read_bytes().decode("ascii").replace("\r\n", "\n")


def test_files_are_up_to_date():
    for name, text in FILES.items():
        assert _read(name) == text, name


def test_no_extra_files():
    assert sorted(p.name for p in OUTPUT.glob("*.tsv")) == sorted(FILES)


def test_line_counts_match_json():
    data = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))
    for key in ("validate", "band", "parse", "serialize", "aggregate", "from_scale", "rounded"):
        assert len(_read(key + ".tsv").splitlines()) == len(data[key]), key
