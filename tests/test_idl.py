"""Check that idl/c3l.webidl is identical to the IDL block in the spec."""

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDL = ROOT / "idl" / "c3l.webidl"
SPEC = ROOT / "spec" / "c3l.bs"


def read(path):
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


def spec_idl():
    blocks = re.findall(r'<pre class="idl"[^>]*>\n(.*?)</pre>', read(SPEC), re.DOTALL)
    assert len(blocks) == 1
    # The spec source escapes < and > inside the block; the standalone file does not.
    return html.unescape(blocks[0])


def test_spec_embeds_the_standalone_idl():
    assert spec_idl() == read(IDL)


def test_idl_declares_the_interface():
    text = read(IDL)
    assert "interface C3LScore" in text
    assert 'enum BandName { "Poor", "Fair", "Average", "Good", "Excellent" };' in text
    for member in (
        "constructor(any score);",
        "readonly attribute unsigned short value;",
        "readonly attribute BandName band;",
        "readonly attribute double halfStars;",
        "readonly attribute double quarterStars;",
        "readonly attribute double tenPoint;",
        "readonly attribute unsigned short hundredPoint;",
        "static C3LScore parse(DOMString input);",
        "static C3LScore aggregate(sequence<C3LScore> scores);",
        "static C3LScore fromScale(double value, double max);",
        "double toScale(double max);",
        "stringifier;",
    ):
        assert member in text, member
