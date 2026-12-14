"""Check the schemas under schemas/ against c3l, using only the standard library.

The real validators (asn1tools, xmllint, jing, pyang, buf, ...) run in
scripts/check_schemas_more.sh. This test reads each schema file as text and
checks that the numeric bounds, the band ranges and the serialization pattern
written in it equal what c3l says, that the pattern accepts exactly the 350
valid strings, and that every example file is listed and not empty.

The patterns are written in XSD, ECMA-262 or Java syntax; for these
constructs (groups, alternation, classes, {n} counts) they mean the same as in
Python's re module, so re.fullmatch is a sound translation.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import c3l

SCHEMAS = Path(__file__).resolve().parent.parent / "schemas"

# Every folder, its schema files, and the example files it must hold.
JSON_VALID = ["valid-band-edge", "valid-full", "valid-minimal", "valid-score-350"]
JSON_INVALID_COMMON = ["invalid-missing-title", "invalid-score-351", "invalid-score-decimal", "invalid-score-zero"]
XML_NAMES = (
    [f"{n}.xml" for n in JSON_VALID + JSON_INVALID_COMMON]
    + ["invalid-serialized-denominator.xml", "invalid-serialized-leading-zero.xml"]
)

EXAMPLES = {
    "asn1": [f"{n}.json" for n in JSON_VALID + JSON_INVALID_COMMON],
    "xsd": XML_NAMES,
    "relaxng": XML_NAMES + ["invalid-band-mismatch.xml", "invalid-serialized-mismatch.xml"],
    "protobuf": [f"{n}.txtpb" for n in JSON_VALID],
    "yang": [
        "invalid-band-mismatch.json", "invalid-missing-title.json", "invalid-score-351.json",
        "invalid-score-zero.json", "invalid-serialized-denominator.json",
        "invalid-serialized-leading-zero.json", "invalid-serialized-mismatch.json",
        "valid-all-bands.json", "valid-minimal.json",
    ],
    "avro": [f"{n}.json" for n in JSON_VALID + ["invalid-missing-title", "invalid-score-decimal"]],
    "openapi": [
        f"{n}.json"
        for n in JSON_VALID + JSON_INVALID_COMMON
        + ["invalid-band-mismatch", "invalid-serialized-denominator", "invalid-serialized-leading-zero"]
    ],
    "graphql": [
        "invalid-band.graphql", "invalid-score-351.graphql", "invalid-score-decimal.graphql",
        "invalid-score-zero.graphql", "invalid-unknown-field.graphql", "valid-aggregate.graphql",
        "valid-rating.graphql", "valid-ratings.graphql",
    ],
}

SCHEMA_FILES = {
    "asn1": ["c3l.asn"],
    "xsd": ["c3l.xsd"],
    "relaxng": ["c3l.rnc", "c3l.rng", "c3l.sch"],
    "protobuf": ["c3l/v1/c3l.proto"],
    "yang": ["c3l-rating.yang"],
    "avro": ["c3l.avsc", "c3l.avdl"],
    "openapi": ["c3l-ratings.yaml"],
    "graphql": ["c3l.graphql"],
}
ALL_FILES = [(folder, name) for folder, names in SCHEMA_FILES.items() for name in names]
ids = [f"{folder}/{name}" for folder, name in ALL_FILES]


def text(folder, name):
    return (SCHEMAS / folder / name).read_text(encoding="utf-8")


# The serialization pattern, as every file spells it. The same text is used
# everywhere so one regular expression finds it.
PATTERN = re.compile(r"\(\[1-9\]\|\[1-9\]\[0-9\][^\"'\n<]*?\|350\)/350")
CANONICAL = "([1-9]|[1-9][0-9]|[12][0-9]{2}|3[0-4][0-9]|350)/350"
BAND_TEXT = re.compile(r"\b(Poor|Fair|Average|Good|Excellent)\b(?: is)?\s+(\d+) to (\d+)", re.IGNORECASE)


# c3l.sch compares the serialized form with concat(score, '/350') and has no pattern.
PATTERN_FILES = [(folder, name) for folder, name in ALL_FILES if name != "c3l.sch"]


@pytest.mark.parametrize(("folder", "name"), PATTERN_FILES, ids=[f"{f}/{n}" for f, n in PATTERN_FILES])
def test_serialization_pattern_is_the_canonical_one(folder, name):
    found = PATTERN.findall(text(folder, name))
    assert found, "no serialization pattern"
    assert all(m == CANONICAL for m in found), found


def test_schematron_builds_the_serialized_form_from_the_score():
    assert "concat(c3l:score, '/350')" in text("relaxng", "c3l.sch")


# Where the pattern has to appear as an enforced rule, not only as a comment.
ENFORCING_PATTERN = ["xsd/c3l.xsd", "relaxng/c3l.rnc", "relaxng/c3l.rng", "yang/c3l-rating.yang", "openapi/c3l-ratings.yaml"]


@pytest.mark.parametrize("path", ENFORCING_PATTERN)
def test_pattern_is_in_an_enforcing_position(path):
    folder, name = path.split("/", 1)
    body = text(folder, name)
    quoted = [
        rf'pattern value="{re.escape(CANONICAL)}"',
        rf'pattern = "{re.escape(CANONICAL)}"',
        rf'<param name="pattern">{re.escape(CANONICAL)}</param>',
        rf"pattern '{re.escape(CANONICAL)}'",
        rf'pattern: "\^{re.escape(CANONICAL)}\$"',
    ]
    assert any(re.search(q, body) for q in quoted)


def test_canonical_pattern_accepts_exactly_the_350_serializations():
    pattern = re.compile(CANONICAL)
    valid = {c3l.serialize(n) for n in range(1, 351)}
    candidates = {f"{n}/350" for n in range(-5, 3000)}
    candidates |= {f"{n:03d}/350" for n in range(1, 100)} | {f"+{n}/350" for n in range(1, 10)}
    candidates |= {f"{n}/{d}" for n in (1, 267, 350) for d in (35, 349, 351, 3500)}
    candidates |= {" 267/350", "267/350 ", "267 /350", "267/ 350", "267", "/350", "", "2.5/350", "267/350/350"}
    assert {c for c in candidates if pattern.fullmatch(c)} == valid


def test_xsd_score_pattern_with_range_accepts_exactly_the_scores():
    score = re.compile(r"[1-9][0-9]{0,2}")
    for name, expected in (("xsd/c3l.xsd", 'pattern value="[1-9][0-9]{0,2}"'),
                           ("relaxng/c3l.rnc", 'pattern = "[1-9][0-9]{0,2}"'),
                           ("relaxng/c3l.rng", '<param name="pattern">[1-9][0-9]{0,2}</param>')):
        folder, file = name.split("/", 1)
        assert expected in text(folder, file)
    accepted = {n for n in range(-5, 3000) if score.fullmatch(str(n)) and 1 <= n <= 350}
    assert accepted == set(range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1))


# Bounds, as each file states them.
BOUNDS = {
    "asn1/c3l.asn": [r"INTEGER \((\d+)\.\.(\d+)\)"],
    "xsd/c3l.xsd": [r'minInclusive value="(\d+)"/>\s*<xs:maxInclusive value="(\d+)"'],
    "relaxng/c3l.rnc": [r'minInclusive = "(\d+)"\s+maxInclusive = "(\d+)"'],
    "relaxng/c3l.rng": [r'name="minInclusive">(\d+)</param>\s*<param name="maxInclusive">(\d+)<'],
    "yang/c3l-rating.yang": [r'range "(\d+)\.\.(\d+)"'],
    "openapi/c3l-ratings.yaml": [r"Score:\s+type: integer\s+minimum: (\d+)\s+maximum: (\d+)"],
    "protobuf/c3l/v1/c3l.proto": [r"integer from (\d+) to (\d+)"],
    "avro/c3l.avsc": [r"integer from (\d+) to (\d+)"],
    "avro/c3l.avdl": [r"integer from (\d+) to (\d+)"],
    "graphql/c3l.graphql": [r"integer from (\d+) to (\d+)"],
}


@pytest.mark.parametrize("path", sorted(BOUNDS))
def test_score_bounds_equal_c3l(path):
    folder, name = path.split("/", 1)
    body = text(folder, name)
    for regex in BOUNDS[path]:
        matches = re.findall(regex, body)
        assert matches, regex
        assert set(matches) == {(str(c3l.MIN_SCORE), str(c3l.MAX_SCORE))}


def test_c3l_constants():
    assert (c3l.MIN_SCORE, c3l.MAX_SCORE, c3l.BAND_WIDTH) == (1, 350, 70)
    assert c3l.BANDS == ("Poor", "Fair", "Average", "Good", "Excellent")


# Band ranges: every file that names them, and the rules that enforce them.
@pytest.mark.parametrize(("folder", "name"), ALL_FILES, ids=ids)
def test_band_ranges_written_in_each_file_equal_c3l(folder, name):
    found = {}
    for band_name, low, high in BAND_TEXT.findall(text(folder, name)):
        found.setdefault(band_name.title(), set()).add((int(low), int(high)))
    assert set(found) == set(c3l.BANDS), found
    for band_name in c3l.BANDS:
        assert found[band_name] == {c3l.band_range(band_name)}, band_name


ENFORCED_BANDS = {
    "relaxng/c3l.sch": r"c3l:band = '(\w+)'\s+and c3l:score &gt;= (\d+)\s+and c3l:score &lt;= (\d+)",
    "yang/c3l-rating.yang": r"\. = '(\w+)' and \.\./score >= (\d+) and \.\./score <= (\d+)",
    "openapi/c3l-ratings.yaml": r"band: \{ const: (\w+) \}\s+then:\s+properties:\s+score: \{ minimum: (\d+), maximum: (\d+) \}",
}


@pytest.mark.parametrize("path", sorted(ENFORCED_BANDS))
def test_enforced_band_ranges_equal_c3l(path):
    folder, name = path.split("/", 1)
    rules = {n: (int(lo), int(hi)) for n, lo, hi in re.findall(ENFORCED_BANDS[path], text(folder, name))}
    assert rules == {n: c3l.band_range(n) for n in c3l.BANDS}


BAND_NAMES = {
    "xsd/c3l.xsd": r'enumeration value="(\w+)"',
    "relaxng/c3l.rnc": r'"(Poor|Fair|Average|Good|Excellent)"',
    "relaxng/c3l.rng": r"<value>(\w+)</value>",
    "yang/c3l-rating.yang": r"enum (\w+) \{",
    "avro/c3l.avsc": r'"symbols": \[([^\]]*)\]',
    "openapi/c3l-ratings.yaml": r"enum: \[([^\]]*)\]",
}


@pytest.mark.parametrize("path", sorted(BAND_NAMES))
def test_band_names_equal_c3l(path):
    folder, name = path.split("/", 1)
    found = re.findall(BAND_NAMES[path], text(folder, name))
    names = re.findall(r"[A-Za-z]+", " ".join(found))
    assert names == list(c3l.BANDS)


def test_band_names_in_the_other_languages():
    assert re.findall(r"^\s+(\w+)\s+\(\d\)", text("asn1", "c3l.asn"), re.MULTILINE) == [b.lower() for b in c3l.BANDS]
    assert re.findall(r"^\s+BAND_(\w+) = \d;", text("protobuf", "c3l/v1/c3l.proto"), re.MULTILINE) == [
        "UNSPECIFIED", *[b.upper() for b in c3l.BANDS]
    ]
    enum = re.search(r"enum Band \{(.*?)\}", text("avro", "c3l.avdl"), re.DOTALL).group(1)
    assert re.findall(r"[A-Za-z]+", enum) == list(c3l.BANDS)
    enum = re.search(r"enum Band \{(.*?)\n\}", text("graphql", "c3l.graphql"), re.DOTALL).group(1)
    assert re.findall(r"^  ([A-Z]+)$", enum, re.MULTILINE) == [b.upper() for b in c3l.BANDS]


# Examples.
@pytest.mark.parametrize("folder", sorted(EXAMPLES))
def test_examples_are_listed_and_not_empty(folder):
    directory = SCHEMAS / folder / "examples"
    actual = sorted(p.name for p in directory.iterdir())
    assert actual == sorted(EXAMPLES[folder])
    for path in directory.iterdir():
        assert path.stat().st_size > 0, path
        assert path.read_text(encoding="utf-8").strip(), path
    assert any(n.startswith("valid-") for n in actual)


@pytest.mark.parametrize("folder", sorted(EXAMPLES))
def test_every_example_is_named_valid_or_invalid(folder):
    assert all(n.startswith(("valid-", "invalid-")) for n in EXAMPLES[folder])


def test_every_schema_folder_has_a_readme_and_the_files_exist():
    for folder, names in SCHEMA_FILES.items():
        assert (SCHEMAS / folder / "README.md").stat().st_size > 0
        for name in names:
            assert (SCHEMAS / folder / name).stat().st_size > 0


def record_of(path):
    """(score, serialized, band) of an example, or None when it has no score."""
    body = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        data = json.loads(body)
        if "c3l-rating:ratings" in data:
            data = data["c3l-rating:ratings"]["rating"][0]
        return data.get("score"), data.get("serialized"), data.get("band")
    if path.suffix == ".xml":
        root = ET.fromstring(body)
        def child(tag):
            node = root.find(f"{{https://wptk.github.io/C3L/ns/1.0}}{tag}")
            return None if node is None else node.text
        score = child("score")
        return (int(score) if score and score.isdigit() else score), child("serialized"), child("band")
    if path.suffix == ".txtpb":
        score = int(re.search(r"^score: (\d+)$", body, re.MULTILINE).group(1))
        serialized = re.search(r'^serialized: "(.*)"$', body, re.MULTILINE)
        band = re.search(r"^band: BAND_(\w+)$", body, re.MULTILINE)
        return score, serialized and serialized.group(1), band and band.group(1).title()
    return None


def consistent(record):
    score, serialized, band = record
    if not isinstance(score, int) or not c3l.is_valid(score):
        return False
    if serialized is not None and serialized != c3l.serialize(score):
        return False
    if band is not None and band.title() != c3l.band(score):
        return False
    return True


RECORD_EXAMPLES = [
    (folder, name)
    for folder, names in EXAMPLES.items()
    for name in names
    if name.endswith((".json", ".xml", ".txtpb"))
]


@pytest.mark.parametrize(("folder", "name"), RECORD_EXAMPLES, ids=[f"{f}/{n}" for f, n in RECORD_EXAMPLES])
def test_valid_examples_agree_with_c3l(folder, name):
    record = record_of(SCHEMAS / folder / "examples" / name)
    if name.startswith("valid-"):
        assert consistent(record)
    elif name in ("invalid-band-mismatch.xml", "invalid-band-mismatch.json", "invalid-serialized-mismatch.xml",
                  "invalid-serialized-mismatch.json", "invalid-serialized-denominator.xml",
                  "invalid-serialized-denominator.json", "invalid-serialized-leading-zero.xml",
                  "invalid-serialized-leading-zero.json"):
        assert not consistent(record)
    elif name.startswith(("invalid-score-", "invalid-missing-title")):
        # Score examples are wrong in the score itself; the missing-title one is wrong elsewhere.
        if name.startswith("invalid-score-"):
            assert not consistent(record)
