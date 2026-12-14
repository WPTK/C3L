"""Sphinx configuration for the C3L specification."""
import re
import sys
from pathlib import Path

from docutils import nodes

# The reference implementation is in src/ at the root of the repository.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

project = "C3L: The 350-Star Rating System"
author = "WPTK"
copyright = "WPTK"
language = "en"
extensions = ["sphinx.ext.doctest"]
exclude_patterns = ["_build"]
nitpicky = True

# The doctests run against the reference implementation.
doctest_global_setup = """
import c3l
from c3l import *


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"
"""

_CHECK = re.compile(r"^(.*?)\s*<([^<>]*)>$", re.S)


def check_role(name, rawtext, text, lineno, inliner, options=None, content=None):
    """:check:`SHOWN <EXPRESSION>` shows SHOWN. tests/test_publishing_numbers.py checks EXPRESSION."""
    match = _CHECK.match(text)
    if not match:
        message = inliner.reporter.error("check role needs SHOWN <EXPRESSION>", line=lineno)
        return [inliner.problematic(rawtext, rawtext, message)], [message]
    shown = match.group(1)
    return [nodes.inline(rawtext, shown, classes=["check"])], []


def setup(app):
    app.add_role("check", check_role)
    return {"parallel_read_safe": True}
