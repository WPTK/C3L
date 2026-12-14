#!/usr/bin/env python3
"""Check everything under rdf/ against the reference implementation c3l.

Needs rdflib and pyshacl (pip install rdflib pyshacl). Exits 0 when every check
passes and 1 otherwise. Usage:

    python scripts/check_rdf.py [-v]

Checks:
  1. Every .ttl, .jsonld, .rdf, .nt and .rq file parses.
  2. c3l.rdf and c3l.nt are isomorphic to c3l.ttl; each Turtle example is
     isomorphic to its JSON-LD twin.
  3. The numbers in the vocabulary, the SKOS scheme, the shapes and the context
     equal c3l (bounds, band ranges, serialization pattern).
  4. Every example is validated with SHACL. A valid example conforms. An invalid
     example fails with exactly the shape and constraint component named in the
     table in rdf/README.md.
  5. The SPARQL queries give the same bands, aggregates and mismatches as c3l,
     on the examples and on all 350 scores.
  6. An OWL 2 RL reasoner run over the vocabulary and the valid examples finds
     no inconsistency and derives schema:ratingValue from c3l:score.
"""

from __future__ import annotations

import argparse
import importlib.util
import random
import re
import sys
import warnings
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import c3l  # noqa: E402
from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef  # noqa: E402
from rdflib.collection import Collection  # noqa: E402
from rdflib.compare import isomorphic  # noqa: E402
from rdflib.namespace import OWL, SH, SKOS, XSD  # noqa: E402

RDF_DIR = ROOT / "rdf"
EXAMPLES = RDF_DIR / "examples"
QUERIES = RDF_DIR / "queries"
C3L = Namespace("https://wptk.github.io/C3L/ns#")
C3LS = Namespace("https://wptk.github.io/C3L/shapes#")
SCHEMA = Namespace("https://schema.org/")
FORMATS = {".ttl": "turtle", ".jsonld": "json-ld", ".rdf": "xml", ".nt": "nt"}

_spec = importlib.util.spec_from_file_location("build_rdf", ROOT / "scripts" / "build_rdf.py")
build_rdf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build_rdf)


class Report:
    def __init__(self, verbose: bool):
        self.verbose = verbose
        self.failures: list[str] = []
        self.passed = 0

    def check(self, condition: bool, message: str) -> None:
        if condition:
            self.passed += 1
            if self.verbose:
                print(f"ok   {message}")
        else:
            self.failures.append(message)
            print(f"FAIL {message}")


def parse(path: Path) -> Graph:
    graph = Graph()
    graph.parse(path, format=FORMATS[path.suffix])
    return graph


def merge(*graphs: Graph) -> Graph:
    """A new graph holding the triples of all the given graphs.

    Graph + Graph in rdflib 7 builds a lazy aggregate that pyshacl and owlrl
    do not handle, so the triples are copied.
    """
    out = Graph()
    for graph in graphs:
        for triple in graph:
            out.add(triple)
    return out


def short(term) -> str:
    """c3ls:Name or sh:Name for a shape or component IRI."""
    text = str(term)
    for prefix, namespace in (("c3ls", C3LS), ("sh", SH), ("c3l", C3L)):
        if text.startswith(str(namespace)):
            return f"{prefix}:{text[len(str(namespace)):]}"
    return text


def int_value(graph: Graph, subject, predicate):
    value = graph.value(subject, predicate)
    return int(value) if isinstance(value, Literal) else None


# --- 1 and 2: parsing and serializations ---------------------------------------------


def check_parsing(report: Report) -> dict[Path, Graph]:
    graphs: dict[Path, Graph] = {}
    for path in sorted(RDF_DIR.rglob("*")):
        if path.suffix in FORMATS:
            try:
                graphs[path] = parse(path)
                report.check(True, f"parses: {path.relative_to(ROOT)}")
            except Exception as error:  # any parser error is a failure
                report.check(False, f"parses: {path.relative_to(ROOT)} ({error})")
    for path in sorted(QUERIES.glob("*.rq")):
        from rdflib.plugins.sparql import prepareQuery

        try:
            prepareQuery(path.read_text(encoding="utf-8"))
            report.check(True, f"parses: {path.relative_to(ROOT)}")
        except Exception as error:
            report.check(False, f"parses: {path.relative_to(ROOT)} ({error})")
    return graphs


def check_serializations(report: Report, graphs: dict[Path, Graph]) -> None:
    source = graphs[RDF_DIR / "c3l.ttl"]
    for name in ("c3l.rdf", "c3l.nt"):
        other = graphs.get(RDF_DIR / name)
        report.check(other is not None and isomorphic(source, other), f"{name} is isomorphic to c3l.ttl")
    # The generated files must also be what the script would write now.
    nt_now = build_rdf.to_ntriples(source)
    nt_file = (RDF_DIR / "c3l.nt").read_text(encoding="utf-8").replace("\r\n", "\n")
    report.check(nt_file == nt_now, "c3l.nt equals the output of scripts/build_rdf.py")
    for ttl in sorted(EXAMPLES.glob("*.ttl")):
        twin = ttl.with_suffix(".jsonld")
        report.check(
            twin in graphs and isomorphic(graphs[ttl], graphs[twin]),
            f"{ttl.name} is isomorphic to {twin.name}",
        )


# --- 3: numbers equal c3l ---------------------------------------------------------------


def restriction_bounds(graph: Graph, datatype) -> tuple[int | None, int | None]:
    head = graph.value(datatype, OWL.withRestrictions)
    low = high = None
    if head is not None:
        for facet in Collection(graph, head):
            low = int_value(graph, facet, XSD.minInclusive) or low
            high = int_value(graph, facet, XSD.maxInclusive) or high
    return low, high


def per_band_numbers(graph: Graph, node) -> tuple[int | None, int | None, URIRef | None]:
    """Score bounds and required band of one of the per-band shapes."""
    low = high = band = None
    for prop in graph.objects(node, SH.property):
        path = graph.value(prop, SH.path)
        if path == C3L.score:
            low, high = int_value(graph, prop, SH.minInclusive), int_value(graph, prop, SH.maxInclusive)
        elif path == C3L.band:
            band = graph.value(prop, SH.hasValue)
    return low, high, band


def check_numbers(report: Report, graphs: dict[Path, Graph]) -> None:
    onto = graphs[RDF_DIR / "c3l.ttl"]
    skos = graphs[RDF_DIR / "bands.skos.ttl"]
    shapes = graphs[RDF_DIR / "shapes.ttl"]

    report.check(
        restriction_bounds(onto, C3L.ScoreValue) == (c3l.MIN_SCORE, c3l.MAX_SCORE),
        "c3l:ScoreValue restricts xsd:integer to 1..350",
    )
    report.check(onto.value(C3L.ScoreValue, OWL.onDatatype) == XSD.integer, "c3l:ScoreValue is based on xsd:integer")
    best = {int(o) for r in onto.objects(C3L.Rating, RDFS.subClassOf)
            if onto.value(r, OWL.onProperty) == SCHEMA.bestRating for o in onto.objects(r, OWL.hasValue)}
    worst = {int(o) for r in onto.objects(C3L.Rating, RDFS.subClassOf)
             if onto.value(r, OWL.onProperty) == SCHEMA.worstRating for o in onto.objects(r, OWL.hasValue)}
    report.check(best == {c3l.MAX_SCORE}, "c3l:Rating has schema:bestRating 350")
    report.check(worst == {c3l.MIN_SCORE}, "c3l:Rating has schema:worstRating 1")
    report.check((C3L.Rating, RDFS.subClassOf, SCHEMA.Rating) in onto, "c3l:Rating is a subclass of schema:Rating")
    report.check((C3L.score, RDFS.subPropertyOf, SCHEMA.ratingValue) in onto, "c3l:score is a subproperty of schema:ratingValue")
    report.check((C3L.score, SKOS.closeMatch, SCHEMA.ratingValue) in onto, "c3l:score is a close match of schema:ratingValue")

    members = Collection(skos, skos.value(C3L.BandOrder, SKOS.memberList))
    report.check([str(m) for m in members] == [str(C3L[n]) for n in c3l.BANDS], "SKOS ordered collection lists the bands in order")
    oneof = onto.value(onto.value(C3L.Band, OWL.equivalentClass), OWL.oneOf)
    report.check(
        [str(m) for m in Collection(onto, oneof)] == [str(C3L[n]) for n in c3l.BANDS],
        "c3l:Band is exactly the five bands",
    )

    or_head = shapes.value(C3LS.BandAgreesWithScoreShape, SH["or"])
    or_members = {str(m) for m in Collection(shapes, or_head)}
    for name in c3l.BANDS:
        lo, hi = c3l.band_range(name)
        node = C3L[name]
        report.check(
            (int_value(onto, node, C3L.lowestScore), int_value(onto, node, C3L.highestScore)) == (lo, hi),
            f"c3l.ttl: {name} is {lo}..{hi}",
        )
        text = f"{lo}-{hi}"
        report.check(skos.value(node, SKOS.notation) == Literal(text), f"bands.skos.ttl: {name} notation {text}")
        note = str(skos.value(node, SKOS.scopeNote))
        report.check(f"{lo} to {hi}" in note, f"bands.skos.ttl: {name} scope note states {lo} to {hi}")
        shape = C3LS[f"{name}Shape"]
        report.check(str(shape) in or_members, f"shapes.ttl: sh:or lists {name}Shape")
        report.check(per_band_numbers(shapes, shape) == (lo, hi, node), f"shapes.ttl: {name}Shape is {lo}..{hi} with band {name}")

    score = C3LS.ScoreShape
    report.check(
        (int_value(shapes, score, SH.minInclusive), int_value(shapes, score, SH.maxInclusive)) == (c3l.MIN_SCORE, c3l.MAX_SCORE),
        "shapes.ttl: ScoreShape is 1..350",
    )
    report.check(shapes.value(score, SH.datatype) == XSD.integer, "shapes.ttl: ScoreShape datatype is xsd:integer")

    pattern = str(shapes.value(C3LS.SerializationShape, SH.pattern))
    candidates = {f"{n}/350" for n in range(-5, 1001)}
    candidates |= {"", "/350", "5/", "5/350/", "05/350", "0/350", "1/351", "1/35", " 5/350", "5/350 ", "5/350\n",
                   "5 /350", "+5/350", "1.0/350", "1e1/350", "٣/350", "350/350/350", "35/0350"}
    expected_pass = set()
    for text in candidates:
        try:
            c3l.parse(text)
            expected_pass.add(text)
        except c3l.C3LError:
            pass
    # XPath semantics: the whole string must match, "$" does not skip a newline.
    actual_pass = {t for t in candidates if re.fullmatch(pattern.lstrip("^").rstrip("$"), t)}
    report.check(actual_pass == expected_pass, "shapes.ttl: pattern accepts exactly what c3l.parse accepts")
    report.check(
        {t for t in actual_pass} >= {c3l.serialize(n) for n in range(1, 351)} and len(expected_pass) == 350,
        "shapes.ttl: pattern accepts all 350 serializations",
    )
    sparql_text = str(shapes.value(shapes.value(C3LS.SerializationAgreesWithScoreShape, SH.sparql), SH.select))
    report.check(pattern in sparql_text.replace('"', "", 0) and f'"{pattern}"' in sparql_text, "shapes.ttl: SPARQL constraint uses the same pattern")

    context = __import__("json").loads((RDF_DIR / "context.jsonld").read_text(encoding="utf-8"))["@context"]
    terms = {"score": C3L.score, "serialization": C3L.serialization, "lowestScore": C3L.lowestScore,
             "highestScore": C3L.highestScore, "Rating": C3L.Rating, "Band": C3L.Band}
    terms.update({name: C3L[name] for name in c3l.BANDS})
    for term, iri in terms.items():
        value = context.get(term)
        expanded = str(C3L) + value.split(":", 1)[1] if isinstance(value, str) and value.startswith("c3l:") else None
        report.check(expanded == str(iri), f"context.jsonld: {term} maps to {short(iri)}")
        report.check((iri, None, None) in onto, f"c3l.ttl defines {short(iri)}")
    report.check(context["band"] == {"@id": "c3l:band", "@type": "@vocab"}, "context.jsonld: band is read as a vocabulary IRI")
    report.check(context["c3l"] == str(C3L), "context.jsonld: c3l prefix is the namespace")


# --- 4: SHACL -----------------------------------------------------------------------------


def parse_table(readme: str) -> dict[str, tuple[bool, set[tuple[str, str]]]]:
    rows = {}
    row = re.compile(r"^\|\s*`([a-z0-9-]+)`\s*\|\s*(valid|invalid)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|", re.M)
    for stem, result, shape, component in row.findall(readme):
        expected = set()
        if result == "invalid":
            expected.add((shape.strip("`"), component.strip("`")))
        rows[stem] = (result == "valid", expected)
    return rows


def violations(data: Graph, shapes: Graph, ontology: Graph) -> tuple[bool, set[tuple[str, str]], int]:
    from pyshacl import validate

    conforms, results, _ = validate(
        data, shacl_graph=shapes, ont_graph=ontology, inference="none", advanced=False, abort_on_first=False
    )
    found = set()
    count = 0
    for result in results.subjects(RDF.type, SH.ValidationResult):
        count += 1
        found.add((short(results.value(result, SH.sourceShape)), short(results.value(result, SH.sourceConstraintComponent))))
    return bool(conforms), found, count


def rating_graph(rows) -> Graph:
    """rows: (id, score-or-None, serialization-or-None, band-or-None)."""
    graph = Graph()
    for ident, score, serialization, band in rows:
        node = URIRef(f"https://example.org/ratings#{ident}")
        graph.add((node, RDF.type, C3L.Rating))
        if score is not None:
            graph.add((node, C3L.score, Literal(score)))
        if serialization is not None:
            graph.add((node, C3L.serialization, Literal(serialization)))
        if band is not None:
            graph.add((node, C3L.band, C3L[band]))
    return graph


def check_shacl(report: Report, graphs: dict[Path, Graph]) -> None:
    shapes = graphs[RDF_DIR / "shapes.ttl"]
    ontology = graphs[RDF_DIR / "c3l.ttl"]
    table = parse_table((RDF_DIR / "README.md").read_text(encoding="utf-8"))
    stems = sorted({p.stem for p in EXAMPLES.iterdir() if p.suffix in (".ttl", ".jsonld")})
    report.check(set(stems) == set(table), "every example is in the README table and every row has files")
    for stem in stems:
        if stem not in table:
            continue
        valid, expected = table[stem]
        for suffix in (".ttl", ".jsonld"):
            path = EXAMPLES / f"{stem}{suffix}"
            conforms, found, _ = violations(graphs[path], shapes, ontology)
            if valid:
                report.check(conforms and not found, f"SHACL: {path.name} conforms")
            else:
                report.check(
                    not conforms and found == expected,
                    f"SHACL: {path.name} fails with exactly {sorted(expected)} (got {sorted(found)})",
                )

    # All 350 scores with their own serialization and band conform.
    full = rating_graph((f"s{n}", n, c3l.serialize(n), c3l.band(n)) for n in range(1, 351))
    conforms, found, _ = violations(full, shapes, ontology)
    report.check(conforms and not found, "SHACL: all 350 scores with serialization and band conform")
    # Each of them with the next band is reported by the band shape, once each.
    wrong = rating_graph(
        (f"s{n}", n, None, c3l.BANDS[(c3l.BANDS.index(c3l.band(n)) + 1) % 5]) for n in range(1, 351)
    )
    conforms, found, count = violations(wrong, shapes, ontology)
    report.check(
        not conforms and found == {("c3ls:BandAgreesWithScoreShape", "sh:OrConstraintComponent")} and count == 350,
        "SHACL: a wrong band is reported for every one of 350 scores",
    )
    # Scores outside the range, or not integers, are reported.
    for bad in (0, -1, 351, 1000):
        conforms, found, _ = violations(rating_graph([("x", bad, None, None)]), shapes, ontology)
        report.check(not conforms and found, f"SHACL: score {bad} is rejected")


# --- 5: SPARQL -----------------------------------------------------------------------------


def run(query: str, graph: Graph):
    return list(graph.query(query))


def valid_scores(graph: Graph) -> dict[URIRef, list[int]]:
    scores: dict[URIRef, list[int]] = {}
    for rating in graph.subjects(RDF.type, C3L.Rating):
        for value in graph.objects(rating, C3L.score):
            if isinstance(value, Literal) and value.datatype == XSD.integer and c3l.is_valid(int(value)):
                scores.setdefault(rating, []).append(int(value))
    return scores


def check_sparql(report: Report, graphs: dict[Path, Graph]) -> None:
    ontology = graphs[RDF_DIR / "c3l.ttl"]
    band_q = (QUERIES / "band-of-rating.rq").read_text(encoding="utf-8")
    agg_q = (QUERIES / "aggregate.rq").read_text(encoding="utf-8")
    mis_q = (QUERIES / "band-mismatch.rq").read_text(encoding="utf-8")

    def band_pairs(graph):
        return {(r.rating, int(r.score), r.band) for r in run(band_q, graph)}

    def aggregate_of(graph):
        row = run(agg_q, graph)[0]
        return (None if row["aggregate"] is None else int(row["aggregate"])), int(row["count"])

    def mismatches(graph):
        return {(r.rating, int(r.score), r.stated, r.expected) for r in run(mis_q, graph)}

    for path in sorted(EXAMPLES.glob("*.ttl")):
        data = graphs[path]
        merged = merge(data, ontology)
        scores = valid_scores(data)
        expected_bands = {(r, s, C3L[c3l.band(s)]) for r, values in scores.items() for s in values}
        report.check(band_pairs(merged) == expected_bands, f"SPARQL band-of-rating on {path.name} equals c3l.band")
        flat = [s for values in scores.values() for s in values]
        expected_agg = (c3l.aggregate(flat), len(flat)) if flat else (None, 0)
        report.check(aggregate_of(merged) == expected_agg, f"SPARQL aggregate on {path.name} equals c3l.aggregate ({expected_agg[0]})")
        expected_mis = set()
        for r, values in scores.items():
            for s in values:
                for stated in data.objects(r, C3L.band):
                    if stated != C3L[c3l.band(s)]:
                        expected_mis.add((r, s, stated, C3L[c3l.band(s)]))
        report.check(mismatches(merged) == expected_mis, f"SPARQL band-mismatch on {path.name} finds {len(expected_mis)}")

    full = merge(rating_graph((f"s{n}", n, None, None) for n in range(1, 351)), ontology)
    expected = {(URIRef(f"https://example.org/ratings#s{n}"), n, C3L[c3l.band(n)]) for n in range(1, 351)}
    report.check(band_pairs(full) == expected, "SPARQL band-of-rating equals c3l.band for all 350 scores")
    shifted = merge(rating_graph((f"s{n}", n, None, c3l.BANDS[(c3l.BANDS.index(c3l.band(n)) + 1) % 5]) for n in range(1, 351)), ontology)
    report.check(len(mismatches(shifted)) == 350, "SPARQL band-mismatch finds all 350 wrong bands")
    right = merge(rating_graph((f"s{n}", n, None, c3l.band(n)) for n in range(1, 351)), ontology)
    report.check(not mismatches(right), "SPARQL band-mismatch finds none when every band is right")

    # Aggregates: every exact half, every pair on a grid, and random lists.
    rng = random.Random(350)
    cases = [[a, b] for a in range(1, 351, 9) for b in range(1, 351, 13)]
    cases += [[100, 101], [1, 2], [349, 350], [350], [1], [1, 1, 2], [1, 1, 1, 2]]
    cases += [[rng.randint(1, 350) for _ in range(rng.randint(1, 12))] for _ in range(150)]
    bad = []
    for scores in cases:
        graph = rating_graph((f"s{i}", s, None, None) for i, s in enumerate(scores))
        got = aggregate_of(graph)
        # c3l.aggregate uses Fractions; the check below is independent of it.
        exact = Fraction(sum(scores), len(scores))
        floor_half = (2 * sum(scores) + len(scores)) // (2 * len(scores))
        if got != (c3l.aggregate(scores), len(scores)) or floor_half != c3l.aggregate(scores) or exact < 0:
            bad.append((scores, got))
    report.check(not bad, f"SPARQL aggregate equals c3l.aggregate on {len(cases)} lists (bad: {bad[:2]})")
    empty = aggregate_of(rating_graph([]))
    report.check(empty[1] == 0, "SPARQL aggregate counts 0 ratings on an empty graph")


# --- 6: OWL reasoning -------------------------------------------------------------------------


def check_owl(report: Report, graphs: dict[Path, Graph]) -> None:
    import owlrl

    ontology = graphs[RDF_DIR / "c3l.ttl"]
    for path in sorted(EXAMPLES.glob("valid-*.ttl")):
        data = merge(graphs[path], ontology)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(data)
        for rating in graphs[path].subjects(RDF.type, C3L.Rating):
            scores = set(graphs[path].objects(rating, C3L.score))
            report.check(
                (rating, RDF.type, SCHEMA.Rating) in data and scores <= set(data.objects(rating, SCHEMA.ratingValue)),
                f"OWL RL: {path.name} {rating.split('#')[-1]} is a schema:Rating with schema:ratingValue",
            )
        errors = [t for t in data.triples((None, None, None)) if str(t[1]).endswith("#ConsistencyError")]
        report.check(not errors, f"OWL RL: {path.name} is consistent with the vocabulary")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the C3L linked data under rdf/.")
    parser.add_argument("-v", "--verbose", action="store_true", help="print every passing check")
    args = parser.parse_args(argv)
    report = Report(args.verbose)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        graphs = check_parsing(report)
        if report.failures:
            print(f"{len(report.failures)} failed; stopping before the other checks")
            return 1
        check_serializations(report, graphs)
        check_numbers(report, graphs)
        check_shacl(report, graphs)
        check_sparql(report, graphs)
        check_owl(report, graphs)
    print(f"{report.passed} checks passed, {len(report.failures)} failed")
    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())
