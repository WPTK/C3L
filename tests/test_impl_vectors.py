"""The flat vector files used by the Rust and C test runners are up to date."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load():
    path = ROOT / "scripts" / "flatten_vectors.py"
    spec = importlib.util.spec_from_file_location("flatten_vectors", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_flat_vectors_are_up_to_date():
    module = _load()
    expected = module.generate()
    for path in module.TARGETS:
        text = path.read_bytes().decode("ascii").replace("\r\n", "\n")
        assert text == expected, f"{path.relative_to(ROOT)} is out of date: run scripts/flatten_vectors.py"


def test_flat_vectors_cover_every_case():
    text = _load().generate()
    counts = {}
    for line in text.splitlines():
        if not line.startswith("#"):
            op = line.split("\t", 1)[0]
            counts[op] = counts.get(op, 0) + 1
    data = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))
    assert counts == {k: len(v) for k, v in data.items() if isinstance(v, list)}
