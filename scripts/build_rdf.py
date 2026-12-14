#!/usr/bin/env python3
"""Generate rdf/c3l.nt (N-Triples) and rdf/c3l.rdf (RDF/XML) from rdf/c3l.ttl.

Needs rdflib. Usage:
    python scripts/build_rdf.py

The Turtle file is the source. The other two are generated and are checked
against it by scripts/check_rdf.py. N-Triples is written with canonical blank
node labels and sorted lines, so it does not change from run to run.
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

from rdflib import Graph
from rdflib.compare import to_canonical_graph

RDF_DIR = Path(__file__).resolve().parent.parent / "rdf"
SOURCE = RDF_DIR / "c3l.ttl"
NTRIPLES = RDF_DIR / "c3l.nt"
RDFXML = RDF_DIR / "c3l.rdf"


def load(path: Path, fmt: str = "turtle") -> Graph:
    graph = Graph()
    graph.parse(path, format=fmt)
    return graph


def to_ntriples(graph: Graph) -> str:
    """N-Triples with canonical blank node labels and sorted lines."""
    canonical = to_canonical_graph(graph)
    lines = canonical.serialize(format="nt", encoding="utf-8").decode("utf-8").splitlines()
    return "\n".join(sorted(line for line in lines if line.strip())) + "\n"


def to_rdfxml(graph: Graph) -> str:
    """Pretty RDF/XML. The byte order of namespaces and blank node labels can
    differ between runs, so the check compares graphs, not bytes."""
    with warnings.catch_warnings():
        # rdflib warns about the blank nodes inside RDF lists; the output is
        # still isomorphic to the source, which scripts/check_rdf.py verifies.
        warnings.simplefilter("ignore", UserWarning)
        return graph.serialize(format="pretty-xml", encoding="utf-8").decode("utf-8")


def main() -> int:
    graph = load(SOURCE)
    NTRIPLES.write_text(to_ntriples(graph), encoding="utf-8", newline="\n")
    RDFXML.write_text(to_rdfxml(graph).replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    print(f"wrote {NTRIPLES.name} and {RDFXML.name} ({len(graph)} triples)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
