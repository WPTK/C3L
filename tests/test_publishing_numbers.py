"""Check that every computed number in the documents under pub/ matches the reference implementation.

Each format marks its computed values in the way that suits it. In every case EXPRESSION is
evaluated against the `c3l` package and its result, as a string, has to equal TEXT.

* AsciiDoc  pub/asciidoc/c3l.adoc    +++<span data-check="EXPRESSION">+++TEXT+++</span>+++
* EPUB      pub/epub/content/*.xhtml <span data-check="EXPRESSION">TEXT</span>
* JATS      pub/jats/c3l.xml         <named-content content-type="check" specific-use="EXPRESSION">TEXT</named-content>
* Akoma Ntoso pub/akn/c3l-act.xml    <inline name="check" title="EXPRESSION">TEXT</inline>
* SRFI-style pub/srfi/srfi-style-c3l.html   <span data-check="EXPRESSION">TEXT</span>
* Sphinx    pub/sphinx/*.rst         :check:`TEXT <EXPRESSION>`   (and the doctests, which sphinx runs)
* Org       pub/org/c3l.org          @@html:<span data-check="EXPRESSION">@@TEXT@@html:</span>@@
* EIP-style pub/eip/eip-0.md         [TEXT](#check "EXPRESSION")
* groff ms  pub/groff-ms/c3l.ms      a line TEXT, then an optional backslash-c, then the comment
                                     backslash-quote CHK EXPRESSION
* SGML      pub/sgml/c3l.sgm         <chk expr="EXPRESSION">TEXT</chk>

Every document also has to carry the ABNF of grammar/c3l.abnf, unchanged.
"""

import contextlib
import html
import io
import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "pub"
ABNF = (ROOT / "grammar" / "c3l.abnf").read_text(encoding="utf-8").rstrip("\n")
MIN_CHECKS = 25


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range, len=len)


def evaluate(expression):
    # eval is deliberate: the expressions come from this repo's own documents, never from user
    # input, and builtins are stripped down to max/min/range/len.
    result = eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    return str(result)


def read(path):
    return path.read_text(encoding="utf-8")


def read_all(pattern):
    return "\n".join(read(p) for p in sorted(PUB.glob(pattern)))


# --- extractors: each returns ([(expression, shown), ...], marker count, abnf text) -------------


def asciidoc():
    text = read(PUB / "asciidoc" / "c3l.adoc")
    pairs = re.findall(r'\+\+\+<span data-check="([^"]+)">\+\+\+(.*?)\+\+\+</span>\+\+\+', text)
    abnf = re.search(r"\[source,abnf\]\n----\n(.*?)\n----", text, re.S).group(1)
    return pairs, text.count("data-check="), abnf


def epub():
    text = read_all("epub/content/*.xhtml")
    pairs = [(html.unescape(e), html.unescape(t))
             for e, t in re.findall(r'<span data-check="([^"]*)">([^<]*)</span>', text)]
    abnf = html.unescape(re.search(r'<pre class="abnf"><code>(.*?)</code></pre>', text, re.S).group(1))
    return pairs, text.count("data-check="), abnf


def jats():
    text = read(PUB / "jats" / "c3l.xml")
    pairs = [(html.unescape(e), html.unescape(t)) for e, t in re.findall(
        r'<named-content content-type="check" specific-use="([^"]*)">([^<]*)</named-content>', text)]
    abnf = html.unescape(re.search(r'<code language="abnf"[^>]*>(.*?)</code>', text, re.S).group(1))
    return pairs, text.count('content-type="check"'), abnf


def akn():
    text = read(PUB / "akn" / "c3l-act.xml")
    pairs = [(html.unescape(e), html.unescape(t)) for e, t in re.findall(
        r'<inline name="check" title="([^"]*)">([^<]*)</inline>', text)]
    abnf = html.unescape(re.search(r'<block name="abnf"[^>]*>(.*?)</block>', text, re.S).group(1))
    return pairs, text.count('name="check"'), abnf


def srfi():
    text = read(PUB / "srfi" / "srfi-style-c3l.html")
    pairs = [(html.unescape(e), html.unescape(t))
             for e, t in re.findall(r'<span data-check="([^"]*)">([^<]*)</span>', text)]
    abnf = html.unescape(re.search(r'<pre class="abnf"><code>(.*?)</code></pre>', text, re.S).group(1))
    return pairs, text.count("data-check="), abnf


def sphinx():
    text = read_all("sphinx/*.rst")
    pairs = [(e, t.strip()) for t, e in re.findall(r":check:`([^`<]*)<([^`>]*)>`", text)]
    block = re.search(r"\.\. code-block:: abnf\n\n((?:   .*\n|\n)+)", text).group(1)
    abnf = "\n".join(line[3:] for line in block.rstrip("\n").split("\n"))
    return pairs, text.count(":check:`"), abnf


def sphinx_doctests():
    """(expression, expected) of every `>>> print(EXPRESSION)` doctest in the Sphinx source."""
    text = read_all("sphinx/*.rst")
    return re.findall(r"^\s+>>> print\((.*)\)\n\s+(.*)$", text, re.M)


def org():
    text = read(PUB / "org" / "c3l.org")
    pairs = re.findall(r'@@html:<span data-check="([^"]+)">@@(.*?)@@html:</span>@@', text)
    abnf = re.search(r"#\+BEGIN_SRC abnf\n(.*?)\n#\+END_SRC", text, re.S).group(1)
    return pairs, text.count("data-check="), abnf


def eip():
    text = read(PUB / "eip" / "eip-0.md")
    pairs = [(e, t) for t, e in re.findall(r'\[([^\]]*)\]\(#check "([^"]*)"\)', text)]
    abnf = re.search(r"```abnf\n(.*?)\n```", text, re.S).group(1)
    return pairs, text.count("(#check "), abnf


def groff():
    text = read(PUB / "groff-ms" / "c3l.ms")
    pairs = []
    for line in text.split("\n"):
        m = re.match(r'^(.*?) ?(?:\\c)?\\"CHK (.*)$', line)
        if m:
            pairs.append((m.group(2), m.group(1)))
    lines = text.split("\n")
    start = lines.index(".nf") + 1
    abnf = "\n".join(lines[start:lines.index(".fi")])
    return pairs, text.count('\\"CHK '), abnf


def sgml():
    text = read(PUB / "sgml" / "c3l.sgm")
    pairs = [(html.unescape(e), t) for e, t in re.findall(r'<chk expr="([^"]*)">([^<]*)</chk>', text)]
    abnf = re.search(r'<codeblock id="abnf-c3l">\n(.*?)\n</codeblock>', text, re.S).group(1)
    return pairs, text.count("<chk "), abnf


FORMATS = {
    "asciidoc": asciidoc,
    "epub": epub,
    "jats": jats,
    "akn": akn,
    "srfi": srfi,
    "sphinx": sphinx,
    "org": org,
    "eip": eip,
    "groff-ms": groff,
    "sgml": sgml,
}
EXTRACTED = {name: fn() for name, fn in FORMATS.items()}
CASES = [(name, e, t) for name, (pairs, _, _) in EXTRACTED.items() for e, t in pairs]


@pytest.mark.parametrize("name", FORMATS)
def test_has_enough_checks(name):
    pairs, markers, _ = EXTRACTED[name]
    assert len({e for e, _ in pairs}) >= MIN_CHECKS
    # Nothing tagged for checking may be left out by a markup slip.
    assert len(pairs) == markers


@pytest.mark.parametrize("name", FORMATS)
def test_abnf_is_the_grammar_file(name):
    assert EXTRACTED[name][2].rstrip("\n") == ABNF


@pytest.mark.parametrize("name, expression, shown", CASES)
def test_number(name, expression, shown):
    assert evaluate(expression) == shown


def test_a_wrong_number_is_caught():
    # The check itself has to fail on a wrong value, or the tests above prove nothing.
    assert evaluate("round_half_up('262.5')") == "263"
    assert evaluate("round_half_up('262.5')") != "262"
    assert evaluate("band(70)") != "Fair"


@pytest.mark.parametrize("expression, expected", sphinx_doctests())
def test_sphinx_doctest_number(expression, expected):
    assert evaluate(expression) == expected


def test_sphinx_doctests_exist():
    assert len(sphinx_doctests()) >= MIN_CHECKS


# --- SRFI-style: the Scheme library in the page and the generated data ------------------------


def test_srfi_library_in_page_is_the_file():
    text = read(PUB / "srfi" / "srfi-style-c3l.html")
    shown = html.unescape(re.search(r'<pre class="scheme" id="c3l-sld"><code>(.*?)</code></pre>', text, re.S).group(1))
    assert shown == read(PUB / "srfi" / "c3l.sld").rstrip("\n")


def test_scheme_vectors_are_current():
    import importlib.util

    spec = importlib.util.spec_from_file_location("generate_scheme_vectors", PUB / "srfi" / "generate_scheme_vectors.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    import json

    expected = module.build(json.loads(read(ROOT / "vectors" / "c3l-vectors.json")))
    assert read(PUB / "srfi" / "c3l-vectors.scm") == expected


# --- Org: the Babel blocks are the algorithms of the document ---------------------------------


def org_namespace():
    text = read(PUB / "org" / "c3l.org")
    prelude = re.search(r"#\+NAME: prelude\n#\+BEGIN_SRC python[^\n]*\n(.*?)\n#\+END_SRC", text, re.S).group(1)
    blocks = re.findall(r"#\+BEGIN_SRC python :noweb no-export\n(.*?)\n#\+END_SRC", text, re.S)
    namespace = {}
    for block in blocks:
        code = block.replace("<<prelude>>", prelude)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, namespace)  # noqa: S102 - this repo's own document
    return namespace


def test_org_algorithms_match_the_implementation():
    ns = org_namespace()
    for w in range(1, 351):
        assert ns["find_band"](w) == c3l.band(w)
        assert ns["serialize"](w) == c3l.serialize(w)
        assert ns["parse"](c3l.serialize(w)) == w
        assert ns["half_stars"](w) == c3l.half_stars(w)
        assert ns["quarter_stars"](w) == c3l.quarter_stars(w)
        assert ns["ten_point"](w) == c3l.ten_point(w)
        assert ns["hundred_point"](w) == c3l.hundred_point(w)
        for m in (3, 4, 5, 10, 100):
            assert ns["to_scale"](w, m) == c3l.to_scale(w, m)
    for text in ("0/350", "0267/350", "351/350", "267/100", "267", "267 / 350", "267.0/350", "+5/350"):
        assert ns["parse"](text) is None
    for scores in ([267, 280], [70, 71], [1, 2], [1, 350], [262, 263], [267, 300, 141]):
        assert ns["aggregate"](scores) == c3l.aggregate(scores)
    assert ns["aggregate"]([]) is None
    for value, maximum in (("7.5", 10), (0, 5), ("0.25", 5), (5, 5), ("5.01", 5), (1, 0)):
        try:
            expected = c3l.from_scale(value, maximum)
        except c3l.C3LError:
            expected = None
        assert ns["from_scale"](value, maximum) == expected
