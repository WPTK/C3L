"""Check the spreadsheet workbook generator without a spreadsheet application."""

import importlib.util
import io
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))


def _builder():
    path = ROOT / "impl" / "spreadsheet" / "build_workbook.py"
    spec = importlib.util.spec_from_file_location("build_workbook", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BUILDER = _builder()


def test_build_is_deterministic():
    assert BUILDER.build() == BUILDER.build()


def test_package_is_a_zip_of_wellformed_xml():
    with zipfile.ZipFile(io.BytesIO(BUILDER.build())) as zf:
        assert zf.testzip() is None
        for name in zf.namelist():
            ET.fromstring(zf.read(name))
        assert "xl/workbook.xml" in zf.namelist()


def test_sheets_hold_every_vector():
    sheets = {s.name: s for s in BUILDER.build_sheets(DATA)}
    expected = {
        "validate": len(DATA["validate"]),
        "band": 350,
        "parse": len(DATA["parse"]),
        "serialize": len(DATA["serialize"]),
        "aggregate": len(DATA["aggregate"]),
        "from_scale": len(DATA["from_scale"]),
        "rounded": 350,
    }
    for name, count in expected.items():
        assert len(sheets[name].rows) == count + 1, name
    assert list(sheets)[0] == "Summary"


def test_control_characters_become_formulas():
    assert BUILDER.literal("267/350") == ("s", "267/350")
    assert BUILDER.literal("1/350\r\n") == ("f", '"1/350"&CHAR(13)&CHAR(10)')
    assert BUILDER.literal("\t1/350") == ("f", 'CHAR(9)&"1/350"')
