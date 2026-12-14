"""Check that every computed number in the DocBook, DITA, TEI, man page, Texinfo and Gherkin
documents under docs/ matches the reference implementation.

Each format marks its computed values in the way that suits it:

* DocBook, DITA and TEI (XML): a processing instruction placed directly before the element
  that holds the text:

      <?c3l-check EXPRESSION?><phrase>TEXT</phrase>

* Manual pages (mdoc) and Texinfo: a trailing comment on the line that shows the values, with
  one or more `EXPRESSION => TEXT` segments separated by ` ;; `:

      Exact halves go up: 262.5 rounds to 263. \\" c3l-check: round_half_up('262.5') => 263   (mdoc)
      Exact halves go up: 262.5 rounds to 263. @c c3l-check: round_half_up('262.5') => 263    (Texinfo)

  TEXT also has to appear in the visible part of the same line.

* Gherkin (docs/gherkin/*.feature): the Examples tables themselves. Each Scenario Outline has a
  checker below that recomputes every row from `c3l`.

In every case the expression is evaluated against the reference implementation and its result,
as a string, has to equal TEXT. The ABNF and IDL blocks in each prose document have to be the
standalone files.
"""

import ast
import html
import re
from fractions import Fraction
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


def parse_result(text):
    try:
        return c3l.parse(text)
    except c3l.C3LError:
        return "failure"


NAMESPACE = {name: getattr(c3l, name) for name in c3l.__all__}
NAMESPACE.update(parse_result=parse_result, max=max, min=min, range=range, len=len)


def evaluate(expression):
    # eval is deliberate: the expressions come from this repo's own documents, never from
    # user input, and builtins are stripped down to the few listed above.
    result = eval(expression, {"__builtins__": {}, **NAMESPACE})  # noqa: S307
    assert not isinstance(result, (float, Fraction)), "format with to_fixed()"
    return str(result)


def read(path):
    return path.read_text(encoding="utf-8")


def standalone(path):
    return path.read_bytes().decode("utf-8").replace("\r\n", "\n")


ABNF = standalone(ROOT / "grammar" / "c3l.abnf")
WEBIDL = standalone(ROOT / "idl" / "c3l.webidl")

# --- XML formats: DocBook, DITA, TEI -------------------------------------------------------

XML_CHECK = re.compile(r"<\?c3l-check ([^?]+)\?><(\w+)(?:\s[^>]*)?>([^<]*)</\2>")

DOCBOOK = DOCS / "docbook" / "c3l.xml"
DITA = sorted((DOCS / "dita" / "topics").glob("*.dita"))
TEI = DOCS / "tei" / "c3l.xml"


def xml_checks(paths):
    checks = []
    for path in paths:
        text = read(path)
        found = XML_CHECK.findall(text)
        # Nothing tagged for checking may be left out by a markup slip.
        assert len(found) == text.count("<?c3l-check "), path
        checks += [(expr, shown, path.name) for expr, _tag, shown in found]
    return checks


XML_DOCUMENTS = {"docbook": [DOCBOOK], "dita": DITA, "tei": [TEI]}
XML_CHECKS = {name: xml_checks(paths) for name, paths in XML_DOCUMENTS.items()}


@pytest.mark.parametrize("name", sorted(XML_DOCUMENTS))
def test_xml_document_has_checks(name):
    assert len({expr for expr, _, _ in XML_CHECKS[name]}) >= 25


@pytest.mark.parametrize(
    "name, expression, shown, where",
    [(name, e, s, w) for name, checks in XML_CHECKS.items() for e, s, w in checks],
)
def test_xml_number(name, expression, shown, where):
    assert evaluate(expression) == shown


def xml_block(paths, xml_id):
    blocks = []
    for path in paths:
        blocks += re.findall(
            rf'<(?:programlisting|codeblock|eg)\b[^>]*\bid="{xml_id}"[^>]*>(.*?)</(?:programlisting|codeblock|eg)>',
            read(path),
            re.DOTALL,
        )
    assert len(blocks) == 1, xml_id
    return html.unescape(blocks[0])


@pytest.mark.parametrize("name", sorted(XML_DOCUMENTS))
def test_xml_abnf_and_idl_are_the_standalone_files(name):
    assert xml_block(XML_DOCUMENTS[name], "abnf-c3l") == ABNF
    assert xml_block(XML_DOCUMENTS[name], "idl-c3l") == WEBIDL


# --- Comment-marker formats: mdoc and Texinfo ----------------------------------------------

MAN7 = DOCS / "man" / "c3l.7"
MAN5 = DOCS / "man" / "c3l.5"
TEXI = DOCS / "texinfo" / "c3l.texi"

MARKERS = {
    "mdoc": r' \\" c3l-check: ',
    "texinfo": r" @c c3l-check: ",
}


COMMENT_LINE = (".\\\"", "@c")


def comment_checks(path, kind):
    """(expression, shown, visible part of the line) for each marker in the file."""
    marker = re.compile(MARKERS[kind])
    checks = []
    for number, line in enumerate(read(path).splitlines(), 1):
        parts = marker.split(line, maxsplit=1)
        if len(parts) == 1 or line.lstrip().startswith(COMMENT_LINE):
            continue
        visible, comment = parts
        for segment in comment.split(" ;; "):
            expression, shown = segment.rsplit(" => ", 1)
            checks.append((expression, shown.strip(), visible, f"{path.name}:{number}"))
    return checks


COMMENT_DOCUMENTS = {
    "man7": (MAN7, "mdoc"),
    "man5": (MAN5, "mdoc"),
    "texinfo": (TEXI, "texinfo"),
}
COMMENT_CHECKS = {
    name: comment_checks(path, kind) for name, (path, kind) in COMMENT_DOCUMENTS.items()
}


def shown_in(shown, visible):
    pattern = rf"(?<![\w.]){re.escape(shown)}(?![\w]|\.\d)"
    return re.search(pattern, visible) is not None


def test_comment_documents_have_checks():
    assert len({c[0] for c in COMMENT_CHECKS["man7"]}) >= 25
    assert len({c[0] for c in COMMENT_CHECKS["texinfo"]}) >= 25
    assert len({c[0] for c in COMMENT_CHECKS["man5"]}) >= 10


@pytest.mark.parametrize("name", sorted(COMMENT_DOCUMENTS))
def test_every_marker_is_read(name):
    # Each marker line in the file (the explanation at the top excepted) yields checks.
    path, _ = COMMENT_DOCUMENTS[name]
    visible_markers = [
        line
        for line in read(path).splitlines()
        if "c3l-check: " in line and not line.lstrip().startswith(COMMENT_LINE)
    ]
    lines_with_checks = {c[3] for c in COMMENT_CHECKS[name]}
    assert len(visible_markers) == len(lines_with_checks)


@pytest.mark.parametrize(
    "name, expression, shown, visible, where",
    [(n, *c) for n, checks in COMMENT_CHECKS.items() for c in checks],
)
def test_comment_number(name, expression, shown, visible, where):
    assert evaluate(expression) == shown
    assert shown_in(shown, visible), f"{shown!r} is not shown on {where}"


def literal_blocks(path, begin, end):
    return [
        block + "\n"
        for block in re.findall(rf"^{begin}\n(.*?)\n{end}$", read(path), re.DOTALL | re.MULTILINE)
    ]


def test_man_abnf_and_idl_are_the_standalone_files():
    blocks = literal_blocks(MAN7, r"\.Bd -literal -offset indent", r"\.Ed")
    assert blocks == [ABNF, WEBIDL]
    assert literal_blocks(MAN5, r"\.Bd -literal -offset indent", r"\.Ed") == [ABNF]


def test_texinfo_abnf_and_idl_are_the_standalone_files():
    assert literal_blocks(TEXI, "@verbatim", "@end verbatim") == [ABNF, WEBIDL]


# --- Gherkin ---------------------------------------------------------------------------------

FEATURES = sorted((DOCS / "gherkin").glob("*.feature"))


def literal(text):
    return ast.literal_eval(text)


def raises(function, *args):
    try:
        function(*args)
    except c3l.C3LError:
        return True
    return False


def numbers(text):
    return [literal(item.strip()) for item in text.split(",")]


def shifts(score):
    back = c3l.from_scale(c3l.quarter_stars(score), 5)
    return c3l.BANDS.index(c3l.band(score)) - c3l.BANDS.index(c3l.band(back))


def lowered(row):
    scores = [w for w in range(int(row["from"]), int(row["to"]) + 1) if shifts(w) != 0]
    return (min(scores), max(scores)) == (int(row["first"]), int(row["last"]))


def keeps_band(row):
    score = int(row["score"])
    back = c3l.from_scale(c3l.quarter_stars(score), 5)
    return (
        back == int(row["back"])
        and c3l.band(score) == row["before"]
        and c3l.band(back) == row["after"]
    )


def lowers_band(row):
    return keeps_band(row) and c3l.to_fixed(
        c3l.quarter_stars(int(row["score"])), 2
    ) == row["quarter"]


DISPLAYS = {"half-star": (c3l.half_stars, 5), "quarter-star": (c3l.quarter_stars, 5)}
DISPLAYS["100-point"] = (c3l.hundred_point, 100)

CHECKERS = {
    "A value is or is not a score": lambda r: c3l.is_valid(literal(r["value"]))
    == (r["answer"] == "yes"),
    "The band of a score at the edges of each band": lambda r: c3l.band(int(r["score"]))
    == r["band"],
    "The range of each band": lambda r: c3l.band_range(r["band"])
    == (int(r["lowest"]), int(r["highest"])),
    "A value that is not a score has no band": lambda r: raises(c3l.band, literal(r["value"])),
    "Serializing a score": lambda r: c3l.serialize(int(r["score"])) == r["text"],
    "Parsing accepts exactly the scores written as text": lambda r: c3l.parse(r["text"])
    == int(r["score"]),
    "Parsing rejects everything else": lambda r: raises(c3l.parse, r["text"]),
    "Whitespace is never trimmed": lambda r: raises(c3l.parse, r["text"]),
    "The aggregate of a list of scores": lambda r: c3l.aggregate(numbers(r["scores"]))
    == int(r["result"]),
    "A list with a value that is not a score cannot be aggregated": lambda r: raises(
        c3l.aggregate, numbers(r["scores"])
    ),
    "Converting a value from a reference scale": lambda r: c3l.from_scale(r["value"], r["max"])
    == int(r["score"]),
    "A value outside its scale cannot be converted": lambda r: raises(
        c3l.from_scale, r["value"], r["max"]
    ),
    "Converting a score to a reference scale": lambda r: c3l.to_fixed(
        c3l.to_scale(int(r["score"]), r["max"]), 2
    )
    == r["shown"],
    "A scale maximum that is not greater than 0 cannot be used": lambda r: raises(
        c3l.to_scale, 267, r["max"]
    ),
    "The four displays of a score": lambda r: (
        c3l.to_fixed(c3l.half_stars(int(r["score"])), 1) == r["half"]
        and c3l.to_fixed(c3l.quarter_stars(int(r["score"])), 2) == r["quarter"]
        and c3l.to_fixed(c3l.ten_point(int(r["score"])), 1) == r["ten"]
        and str(c3l.hundred_point(int(r["score"]))) == r["hundred"]
    ),
    "The quarter-star clamp raises 0.00 to 0.25": lambda r: c3l.to_fixed(
        c3l.quarter_stars(int(r["score"])), 2
    )
    == r["quarter"],
    "A quarter-star round trip can lower the band": lowers_band,
    "A quarter-star round trip that keeps the band": keeps_band,
    "The scores whose band is lowered by a quarter-star round trip": lowered,
    "Round trips through the other displays": lambda r: c3l.from_scale(
        DISPLAYS[r["display"]][0](267), DISPLAYS[r["display"]][1]
    )
    == int(r["back"]),
}


def table_rows(lines, start):
    """Rows (as dicts) of the table that begins at lines[start]."""
    rows = []
    header = None
    for line in lines[start:]:
        line = line.strip()
        if not line.startswith("|"):
            break
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if header is None:
            header = cells
        else:
            rows.append(dict(zip(header, cells)))
    return rows


def feature_rows():
    """(feature file, outline title, row) for every Examples row of every Scenario Outline."""
    result = []
    for path in FEATURES:
        lines = read(path).splitlines()
        title = None
        for index, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("Scenario Outline:"):
                title = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("Scenario:"):
                title = None
            elif stripped.startswith("Examples") and title is not None:
                for row in table_rows(lines, index + 1):
                    result.append((path.name, title, row))
    return result


FEATURE_ROWS = feature_rows()


def test_gherkin_has_examples():
    assert len(FEATURE_ROWS) >= 25
    assert {f.name for f in FEATURES} >= {
        "bands.feature",
        "serialization.feature",
        "aggregation.feature",
        "conversion.feature",
        "rounded_variants.feature",
    }


def test_every_outline_has_a_checker_and_every_checker_is_used():
    titles = {title for _, title, _ in FEATURE_ROWS}
    assert titles == set(CHECKERS)


@pytest.mark.parametrize(
    "name, title, row",
    FEATURE_ROWS,
    ids=[f"{n}:{t}:{'|'.join(r.values())}" for n, t, r in FEATURE_ROWS],
)
def test_gherkin_row(name, title, row):
    assert CHECKERS[title](row), row
