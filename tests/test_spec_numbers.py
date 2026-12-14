"""Check that every computed number in the spec matches the implementation.

In spec/c3l.bs, each value that comes out of a calculation is wrapped as

    <span data-check="EXPRESSION">TEXT</span>

EXPRESSION is evaluated against the reference implementation and its result,
as a string, has to equal TEXT.
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

SPEC = Path(__file__).resolve().parent.parent / "spec" / "c3l.bs"
CHECK = re.compile(r'<span data-check="([^"]+)">([^<]*)</span>')


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range, len=len)

CHECKS = CHECK.findall(SPEC.read_text(encoding="utf-8"))


def test_spec_has_checks():
    assert len(CHECKS) >= 80
    # Nothing tagged for checking may be left out by a markup slip.
    assert len(CHECKS) == SPEC.read_text(encoding="utf-8").count("data-check=")


@pytest.mark.parametrize("expression, shown", CHECKS)
def test_spec_number(expression, shown):
    # eval is deliberate: the expressions come from this repo's own spec file,
    # never from user input, and builtins are stripped down to max/min/range.
    result = eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    assert str(result) == shown
