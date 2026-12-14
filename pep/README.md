# PEP

`pep-c3l.rst` is the C3L specification as a PEP-style reStructuredText document, following
[PEP 12](https://peps.python.org/pep-0012/). It is Informational and proposes no change to Python.
`PEP: 9999` is the PEP 12 placeholder number. The `Created` date is filled in by docutils when the
document is built.

Build, from the repository root:

```sh
scripts/build_docs_ietf_respec_pep.sh _site
```

This writes `_site/pep/index.html`. To build the document alone:

```sh
pip install docutils
python -m docutils --reader pep --writer html5 --strict pep/pep-c3l.rst pep.html
```

Computed values are reStructuredText substitutions (`.. |q-val| replace:: 3.75`).
`tests/test_document_numbers.py` has a table of the expression behind each substitution name and
checks each value against the reference implementation.
