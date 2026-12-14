"""Check that the numbers in the Ecmarkup spec and the Typst paper match the implementation.

ecmarkup/spec.emu uses the same marker as the Bikeshed spec:

    <span data-check="EXPRESSION">TEXT</span>

paper/c3l.typ wraps each computed value in a call of a function that only
returns its content:

    #chk("EXPRESSION")[TEXT]

In both files EXPRESSION is evaluated against the reference implementation and
its result, as a string, has to equal TEXT.
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
EMU = ROOT / "ecmarkup" / "spec.emu"
TYP = ROOT / "paper" / "c3l.typ"

EMU_CHECK = re.compile(r'<span data-check="([^"]+)">([^<]*)</span>')
TYP_CHECK = re.compile(r'#chk\("([^"]+)"\)\[([^\]]*)\]')


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range, len=len)


def evaluate(expression):
    # eval is deliberate: the expressions come from this repo's own documents,
    # never from user input, and builtins are stripped down to max/min/range.
    return eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307


EMU_TEXT = EMU.read_text(encoding="utf-8")
TYP_TEXT = TYP.read_text(encoding="utf-8")
EMU_CHECKS = EMU_CHECK.findall(EMU_TEXT)
TYP_CHECKS = TYP_CHECK.findall(TYP_TEXT)


def test_emu_has_checks():
    assert len(EMU_CHECKS) >= 25
    # Nothing tagged for checking may be left out by a markup slip.
    assert len(EMU_CHECKS) == EMU_TEXT.count("data-check=")


def test_typst_has_checks():
    assert len(TYP_CHECKS) >= 10
    assert len(TYP_CHECKS) == TYP_TEXT.count('#chk("')


def test_emu_covers_every_operation():
    # Every named operation in the task is defined, with a typed signature.
    for name in (
        "RoundHalfUp",
        "IsC3LScore",
        "FindBand",
        "SerializeC3LScore",
        "ParseC3LScore",
        "AggregateC3LScores",
        "ConvertToReferenceScale",
        "ConvertFromReferenceScale",
        "HalfStarValue",
        "QuarterStarValue",
        "OneDecimalTenPointValue",
        "IntegerHundredPointValue",
    ):
        assert re.search(rf"<h1>\s*{name} \(\s*_\w+_: [^)]*\): ", EMU_TEXT), name


@pytest.mark.parametrize("expression, shown", EMU_CHECKS)
def test_emu_number(expression, shown):
    result = evaluate(expression)
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    assert str(result) == shown


@pytest.mark.parametrize("expression, shown", TYP_CHECKS)
def test_typst_number(expression, shown):
    result = evaluate(expression)
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    assert str(result) == shown
