# C3L as a Metanorma document

`c3l.adoc` is the C3L specification written as an ISO-style standard in
Metanorma AsciiDoc: Foreword, Introduction, Scope, Terms and definitions,
normative clauses using "shall", two informative annexes and a Bibliography.
It carries the same normative content as `../spec/c3l.bs`.

## Flavour

The document uses the **generic** flavour (`metanorma-generic`, document
class `generic`). The ISO flavour stamps ISO branding and copyright on its
output, which this project has no right to claim, so it is not used. The
generic flavour is configured by `metanorma.yml` in this directory: the
organization is WPTK and the only document type is `standard`. No custom
colours or branding are applied; the flavour's default look is used.

## Build

From the repository root, with Docker:

```sh
scripts/build_metanorma.sh out
```

This runs the official `metanorma/metanorma` image and writes
`out/metanorma/index.html` (and `index.pdf` if produced). The Docker call is
the single function `run_metanorma` in that script. Equivalent by hand:

```sh
docker run --rm -v "$PWD/metanorma:/metanorma" -w /metanorma \
  metanorma/metanorma metanorma compile -t generic -x html,pdf c3l.adoc
```

## Checks without Metanorma

`python -m pytest tests/test_metanorma_numbers.py` checks every computed
number in `c3l.adoc` against the Python reference implementation and that
every table, example and `[stem]` block is closed. It does not compile the
document.

Generated files are ignored by `metanorma/.gitignore`.
