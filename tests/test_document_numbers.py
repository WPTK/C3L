"""Check that every computed number in the Internet-Draft, the ReSpec document
and the PEP matches the reference implementation.

Each document marks its computed values in the way that suits its format:

* ReSpec (respec/index.html), like the Bikeshed spec:

      <span data-check="EXPRESSION">TEXT</span>

* Internet-Draft (ietf/draft-wptk-c3l-00.md, kramdown-rfc): the value is
  followed at once by a kramdown comment span that kramdown drops from the
  output:

      TEXT{::comment}@ EXPRESSION{:/comment}

* PEP (pep/pep-c3l.rst): each value is a reStructuredText substitution, and the
  table PEP_SUBSTITUTIONS below gives the expression for each substitution name:

      .. |q-val| replace:: 3.75

In every case EXPRESSION is evaluated against the reference implementation and
its result, as a string, has to equal TEXT.
"""

import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
RESPEC = ROOT / "respec" / "index.html"
IETF = ROOT / "ietf" / "draft-wptk-c3l-00.md"
PEP = ROOT / "pep" / "pep-c3l.rst"


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range)


def evaluate(expression):
    # eval is deliberate: the expressions come from this repo's own documents
    # and from the table below, never from user input, and builtins are
    # stripped down to max/min/range.
    result = eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    return str(result)


def read(path):
    return path.read_text(encoding="utf-8")


# --- ReSpec ---------------------------------------------------------------

RESPEC_CHECK = re.compile(r'<span data-check="([^"]+)">([^<]*)</span>')
RESPEC_CHECKS = RESPEC_CHECK.findall(read(RESPEC))


def test_respec_has_checks():
    assert len({expr for expr, _ in RESPEC_CHECKS}) >= 25
    # Nothing tagged for checking may be left out by a markup slip.
    assert len(RESPEC_CHECKS) == read(RESPEC).count("data-check=")


@pytest.mark.parametrize("expression, shown", RESPEC_CHECKS)
def test_respec_number(expression, shown):
    assert evaluate(expression) == shown


# --- Internet-Draft -------------------------------------------------------

IETF_CHECK = re.compile(r"([A-Za-z0-9./]+)\{::comment\}@ (.+?)\{:/comment\}")
IETF_CHECKS = [(expr, shown) for shown, expr in IETF_CHECK.findall(read(IETF))]


def test_ietf_has_checks():
    assert len({expr for expr, _ in IETF_CHECKS}) >= 25
    assert len(IETF_CHECKS) == read(IETF).count("{::comment}")


@pytest.mark.parametrize("expression, shown", IETF_CHECKS)
def test_ietf_number(expression, shown):
    assert evaluate(expression) == shown


# --- PEP ------------------------------------------------------------------

PEP_SUBSTITUTIONS = {
    "r-262-5": "round_half_up('262.5')",
    "r-2-5": "round_half_up('2.5')",
    "poor-lo": "band_range('Poor')[0]",
    "poor-hi": "band_range('Poor')[1]",
    "fair-lo": "band_range('Fair')[0]",
    "fair-hi": "band_range('Fair')[1]",
    "avg-lo": "band_range('Average')[0]",
    "avg-hi": "band_range('Average')[1]",
    "good-lo": "band_range('Good')[0]",
    "good-hi": "band_range('Good')[1]",
    "exc-lo": "band_range('Excellent')[0]",
    "exc-hi": "band_range('Excellent')[1]",
    "b70": "band(70)",
    "b71": "band(71)",
    "b140": "band(140)",
    "b141": "band(141)",
    "b210": "band(210)",
    "b211": "band(211)",
    "b280": "band(280)",
    "b281": "band(281)",
    "p-267": "parse('267/350')",
    "p-1": "parse('1/350')",
    "p-350": "parse('350/350')",
    "p-0": "parse_result('0/350')",
    "p-0267": "parse_result('0267/350')",
    "p-351": "parse_result('351/350')",
    "p-267-100": "parse_result('267/100')",
    "p-267-noslash": "parse_result('267')",
    "p-267-spaces": "parse_result('267 / 350')",
    "p-267-decimal": "parse_result('267.0/350')",
    "agg-267-280": "aggregate([267, 280])",
    "agg-70-71": "aggregate([70, 71])",
    "agg-band": "band(aggregate([70, 71]))",
    "agg-267-300-141": "aggregate([267, 300, 141])",
    "agg-1-2": "aggregate([1, 2])",
    "agg-262-263": "aggregate([262, 263])",
    "agg-1-350": "aggregate([1, 350])",
    "from-7-5": "from_scale('7.5', 10)",
    "from-0-5": "from_scale(0, 5)",
    "from-0-100": "from_scale(0, 100)",
    "from-0-25": "from_scale('0.25', 5)",
    "from-q267": "from_scale(quarter_stars(267), 5)",
    "from-h267": "from_scale(half_stars(267), 5)",
    "from-h100": "from_scale(hundred_point(267), 100)",
    "band-from-q267": "band(from_scale(quarter_stars(267), 5))",
    "sc5": "to_fixed(to_scale(267, 5), 2)",
    "sc10": "to_fixed(to_scale(267, 10), 2)",
    "sc100": "to_fixed(to_scale(267, 100), 2)",
    "sc4": "to_fixed(to_scale(267, 4), 2)",
    "sc3": "to_fixed(to_scale(267, 3), 2)",
    "half-zero-max": "max(w for w in range(1, 351) if half_stars(w) == 0)",
    "clamp-lo": (
        "min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)"
    ),
    "clamp-hi": (
        "max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)"
    ),
    "q9": "to_fixed(quarter_stars(9), 2)",
    "q350": "to_fixed(quarter_stars(350), 2)",
    "q5": "to_fixed(quarter_stars(5), 2)",
    "b267": "band(267)",
    "ser267": "serialize(267)",
    "raw5": "to_fixed(to_scale(267, 5), 4)",
    "raw5x2": "to_fixed(to_scale(267, 5) * 2, 4)",
    "h-round": "round_half_up(to_scale(267, 5) * 2)",
    "h-val": "to_fixed(half_stars(267), 1)",
    "raw5x4": "to_fixed(to_scale(267, 5) * 4, 4)",
    "q-round": "round_half_up(to_scale(267, 5) * 4)",
    "q-val": "to_fixed(quarter_stars(267), 2)",
    "t-raw": "to_fixed(to_scale(267, 10), 4)",
    "t-val": "to_fixed(ten_point(267), 1)",
    "h100-raw": "to_fixed(to_scale(267, 100), 4)",
    "h100-val": "hundred_point(267)",
    "bottom-raw": "to_fixed(to_scale(5, 5), 4)",
}

PEP_TEXT = read(PEP)
PEP_DEFINITION = re.compile(r"^\.\. \|([^|]+)\| replace:: (.*)$", re.MULTILINE)
PEP_DEFINITIONS = dict(PEP_DEFINITION.findall(PEP_TEXT))


def test_pep_has_checks():
    assert len(PEP_SUBSTITUTIONS) >= 25
    # Every substitution in the PEP is checked, and every check has a value.
    assert set(PEP_DEFINITIONS) == set(PEP_SUBSTITUTIONS)
    assert PEP_TEXT.count("replace::") == len(PEP_DEFINITIONS)


@pytest.mark.parametrize("name", sorted(PEP_SUBSTITUTIONS))
def test_pep_number(name):
    assert evaluate(PEP_SUBSTITUTIONS[name]) == PEP_DEFINITIONS[name]
    # A value that nothing refers to would be a number nobody reads.
    body = PEP_DEFINITION.sub("", PEP_TEXT)
    assert f"|{name}|" in body


# --- Internet-Draft: the ABNF accepts what the parsing algorithm accepts ----

def _abnf_rules(text):
    block = re.search(r"~~~ abnf\n(.*?)\n~~~", text, re.DOTALL).group(1)
    block = re.sub(r";[^\n]*", "", block)
    rules, current = {}, None
    for line in block.splitlines():
        if not line.strip():
            continue
        if line[0] not in " \t":
            name, _, expr = line.partition("=")
            current = name.strip()
            rules[current] = expr
        else:
            rules[current] += " " + line
    return rules


def _abnf_regex(rules, name):
    """Translate the small ABNF subset used in the draft to a regex."""
    tokens = re.findall(r'"[^"]*"|%x[0-9A-Fa-f]+(?:-[0-9A-Fa-f]+)?|[()/]|[A-Za-z][\w-]*',
                        rules[name])
    pos = 0

    def alternation():
        nonlocal pos
        parts = [concatenation()]
        while pos < len(tokens) and tokens[pos] == "/":
            pos += 1
            parts.append(concatenation())
        return "(?:" + "|".join(parts) + ")"

    def concatenation():
        nonlocal pos
        out = ""
        while pos < len(tokens) and tokens[pos] not in "/)":
            out += element()
        return out

    def element():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        if token == "(":
            inner = alternation()
            assert tokens[pos] == ")"
            pos += 1
            return inner
        if token.startswith('"'):
            return re.escape(token[1:-1])
        if token.startswith("%x"):
            low, _, high = token[2:].partition("-")
            low = chr(int(low, 16))
            return f"[{low}-{chr(int(high, 16))}]" if high else re.escape(low)
        if token == "DIGIT":
            return "[0-9]"
        return _abnf_regex(rules, token)

    return alternation()


def test_ietf_abnf_matches_parser():
    rules = _abnf_rules(read(IETF))
    pattern = re.compile(_abnf_regex(rules, "c3l-string"))
    candidates = {f"{n}/350" for n in range(0, 1200)}
    candidates |= {f"0{n}/350" for n in range(0, 400)}
    candidates |= {
        "", "/", "/350", "267", "267/", "267/35", "267/3500", "267/0350",
        "267 / 350", " 267/350", "267/350 ", "267.0/350", "267/350.0", "-1/350",
        "267/350/350", "٣/350",
    }
    for text in sorted(candidates):
        assert bool(pattern.fullmatch(text)) == (parse_result(text) != "failure"), text
