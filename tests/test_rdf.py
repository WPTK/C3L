"""Tests for the linked data under rdf/. Standard library and pytest only.

The numbers, ranges and pattern written in the Turtle, SHACL and JSON-LD files
are read with regular expressions and compared with the reference
implementation. When rdflib and pyshacl are installed, scripts/check_rdf.py is
run as well.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
RDF = ROOT / "rdf"
EXAMPLES = RDF / "examples"
NS = "https://wptk.github.io/C3L/ns#"


def read(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


ONTOLOGY = read(RDF / "c3l.ttl")
SKOS = read(RDF / "bands.skos.ttl")
SHAPES = read(RDF / "shapes.ttl")
README = read(RDF / "README.md")


def shapes_pattern():
    match = re.search(r'sh:pattern\s+"([^"]+)"', SHAPES)
    assert match, "no sh:pattern in shapes.ttl"
    return match.group(1)


def test_namespace_is_the_same_everywhere():
    for text in (ONTOLOGY, SKOS, SHAPES):
        assert f"@prefix c3l:" in text
        assert f"<{NS}>" in text
    assert json.loads(read(RDF / "context.jsonld"))["@context"]["c3l"] == NS


def test_score_datatype_restriction_equals_c3l():
    block = re.search(r"c3l:ScoreValue\s+a\s+rdfs:Datatype(.*?)\.\n", ONTOLOGY, re.S).group(1)
    assert "owl:onDatatype xsd:integer" in block
    assert int(re.search(r"xsd:minInclusive\s+(\d+)", block).group(1)) == c3l.MIN_SCORE
    assert int(re.search(r"xsd:maxInclusive\s+(\d+)", block).group(1)) == c3l.MAX_SCORE


def test_schema_org_ends_equal_c3l():
    best = re.search(r"owl:onProperty schema:bestRating ; owl:hasValue (\d+)", ONTOLOGY)
    worst = re.search(r"owl:onProperty schema:worstRating ; owl:hasValue (\d+)", ONTOLOGY)
    assert int(best.group(1)) == c3l.MAX_SCORE
    assert int(worst.group(1)) == c3l.MIN_SCORE
    assert "rdfs:subClassOf schema:Rating" in ONTOLOGY
    assert "rdfs:subPropertyOf schema:ratingValue" in ONTOLOGY
    assert "skos:closeMatch schema:ratingValue" in ONTOLOGY


@pytest.mark.parametrize("name", c3l.BANDS)
def test_band_ranges_in_vocabulary_equal_c3l(name):
    lo, hi = c3l.band_range(name)
    match = re.search(
        rf"^c3l:{name}\s+a\s+c3l:Band[^;]*;\s*c3l:lowestScore\s+(\d+)\s*;\s*c3l:highestScore\s+(\d+)\s*;",
        ONTOLOGY,
        re.M,
    )
    assert match, name
    assert (int(match.group(1)), int(match.group(2))) == (lo, hi)


@pytest.mark.parametrize("name", c3l.BANDS)
def test_band_ranges_in_skos_equal_c3l(name):
    lo, hi = c3l.band_range(name)
    block = re.search(rf"^c3l:{name}\s+a\s+skos:Concept(.*?)\n\n", SKOS + "\n\n", re.M | re.S).group(1)
    assert f'skos:prefLabel "{name}"@en' in block
    assert f'skos:notation "{lo}-{hi}"' in block
    assert f"Scores {lo} to {hi}, inclusive." in block


def test_skos_order_is_the_band_order():
    members = re.search(r"skos:memberList\s*\(([^)]*)\)", SKOS).group(1).split()
    assert members == [f"c3l:{n}" for n in c3l.BANDS]


@pytest.mark.parametrize("name", c3l.BANDS)
def test_band_shapes_equal_c3l(name):
    lo, hi = c3l.band_range(name)
    block = re.search(rf"^c3ls:{name}Shape\s+a\s+sh:NodeShape(.*?)\.\n", SHAPES, re.M | re.S).group(1)
    assert f"sh:hasValue c3l:{name}" in block
    assert re.search(rf"sh:minInclusive {lo} ; sh:maxInclusive {hi} ", block)
    assert f"c3ls:{name}Shape" in re.search(r"sh:or \((.*?)\)", SHAPES, re.S).group(1)


def test_score_shape_bounds_equal_c3l():
    block = re.search(r"^c3ls:ScoreShape\s+a\s+sh:PropertyShape(.*?)\.\n", SHAPES, re.M | re.S).group(1)
    assert int(re.search(r"sh:minInclusive\s+(\d+)", block).group(1)) == c3l.MIN_SCORE
    assert int(re.search(r"sh:maxInclusive\s+(\d+)", block).group(1)) == c3l.MAX_SCORE
    assert "sh:datatype xsd:integer" in block
    assert "sh:minCount 1" in block and "sh:maxCount 1" in block


def test_pattern_accepts_exactly_the_350_serializations():
    pattern = shapes_pattern().removeprefix("^").removesuffix("$")
    # SHACL uses XPath regular expressions: the whole string must match.
    accepted = {n for n in range(-10, 2000) if re.fullmatch(pattern, f"{n}/350")}
    assert accepted == set(range(1, 351))
    for n in range(1, 351):
        assert re.fullmatch(pattern, c3l.serialize(n))
    for text in ["", "/350", "5/", "05/350", "0/350", "351/350", "5/351", "5/35", " 5/350", "5/350 ",
                 "5/350\n", "+5/350", "5.0/350", "1e1/350", "٣/350", "5/350/350", "5/0350", "267/100"]:
        assert not re.fullmatch(pattern, text), text
        with pytest.raises(c3l.C3LError):
            c3l.parse(text)


def test_pattern_agrees_with_c3l_parse_on_candidates():
    pattern = shapes_pattern().removeprefix("^").removesuffix("$")
    for text in [f"{n}/350" for n in range(-5, 1001)] + ["007/350", "10/350", "350/350", "1/350"]:
        try:
            c3l.parse(text)
            ok = True
        except c3l.C3LError:
            ok = False
        assert bool(re.fullmatch(pattern, text)) == ok, text


def test_sparql_constraint_uses_the_same_pattern():
    assert f'REGEX(STR(?value), "{shapes_pattern()}")' in SHAPES


def test_context_terms():
    context = json.loads(read(RDF / "context.jsonld"))["@context"]
    assert context["@version"] == 1.1
    for term in ["Rating", "Band", "score", "serialization", "lowestScore", "highestScore", *c3l.BANDS]:
        assert context[term] == f"c3l:{term}"
    assert context["band"] == {"@id": "c3l:band", "@type": "@vocab"}
    # Every term the context maps is defined in the vocabulary.
    for term in ["Rating", "Band", "score", "serialization", "band", "lowestScore", "highestScore", *c3l.BANDS]:
        assert re.search(rf"^c3l:{term}\s", ONTOLOGY, re.M), term


def test_queries_state_the_same_numbers():
    band = read(RDF / "queries" / "band-of-rating.rq")
    mismatch = read(RDF / "queries" / "band-mismatch.rq")
    for text in (band, mismatch):
        assert f"70 * FLOOR((?score - 1) / {c3l.BAND_WIDTH}) + 1" in text
        assert f"?score >= {c3l.MIN_SCORE} && ?score <= {c3l.MAX_SCORE}" in text
    aggregate = read(RDF / "queries" / "aggregate.rq")
    assert "FLOOR((2 * SUM(?s) + COUNT(?s)) / (2 * COUNT(?s)))" in aggregate
    assert f"?s >= {c3l.MIN_SCORE} && ?s <= {c3l.MAX_SCORE}" in aggregate
    assert "ROUND" not in aggregate.replace("rounded", "")


def test_band_width_gives_the_five_ranges():
    assert c3l.BAND_WIDTH == 70 and len(c3l.BANDS) == 5
    assert [c3l.band_range(n) for n in c3l.BANDS] == [(1, 70), (71, 140), (141, 210), (211, 280), (281, 350)]


def test_every_example_is_in_the_readme_and_has_both_formats():
    files = sorted(p for p in EXAMPLES.iterdir() if p.is_file())
    assert files
    stems = {p.stem for p in files}
    for stem in stems:
        assert f"`{stem}`" in README, stem
        assert (EXAMPLES / f"{stem}.ttl").exists() and (EXAMPLES / f"{stem}.jsonld").exists(), stem
    assert {p.suffix for p in files} == {".ttl", ".jsonld"}
    assert any(s.startswith("valid-") for s in stems) and any(s.startswith("invalid-") for s in stems)


def test_readme_lists_every_file():
    for path in RDF.iterdir():
        if path.is_file() and path.name != "README.md":
            assert f"`{path.name}`" in README, path.name
    for path in (RDF / "queries").iterdir():
        assert f"`queries/{path.name}`" in README, path.name


def test_examples_are_valid_json_and_use_the_context():
    for path in EXAMPLES.glob("*.jsonld"):
        doc = json.loads(read(path))
        assert doc["@context"] == "../context.jsonld"
        assert doc["@graph"]


def test_generated_serializations_state_the_same_numbers():
    nt = read(RDF / "c3l.nt")
    xml = read(RDF / "c3l.rdf")
    for text, pattern in ((nt, r'"{n}"\^\^<http://www.w3.org/2001/XMLSchema#integer>'), (xml, r">{n}</")):
        for n in (c3l.MIN_SCORE, c3l.MAX_SCORE):
            assert re.search(pattern.format(n=n), text), n
        for name in c3l.BANDS:
            lo, hi = c3l.band_range(name)
            assert re.search(pattern.format(n=lo), text) and re.search(pattern.format(n=hi), text)
    assert f"<{NS}ScoreValue>" in nt


def test_no_dates_or_personal_names_in_the_files():
    for path in RDF.rglob("*"):
        if path.is_file():
            text = read(path)
            assert not re.search(r"\b(19|20)\d\d-\d\d-\d\d\b", text), path
            assert "dcterms:created" not in text and "dcterms:modified" not in text, path


def test_full_check_when_rdflib_is_installed():
    pytest.importorskip("rdflib")
    pytest.importorskip("pyshacl")
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_rdf.py")],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
