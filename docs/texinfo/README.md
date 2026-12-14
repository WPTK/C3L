# C3L as a Texinfo manual

The C3L specification as a Texinfo manual: `c3l.texi`, with chapters, an `@menu` for every node,
`@deftypefn` entries for the programming interface and a concept index.

Every computed number carries a trailing comment on its line, for example
`... so 70 is Poor. @c c3l-check: band(70) => Poor`. `tests/test_docs_more_numbers.py` evaluates
each expression against the reference implementation (`src/c3l`), compares the result with the text
after `=>`, and checks that the text is on the line. The ABNF and IDL blocks (`@verbatim`) are
compared with `grammar/c3l.abnf` and `idl/c3l.webidl`.

## Build

With `makeinfo` (GNU Texinfo 7):

    cd docs/texinfo
    makeinfo --error-limit=0 --no-split --html -o ../../out/index.html c3l.texi
    makeinfo --error-limit=0 --no-split --info -o ../../out/c3l.info c3l.texi

Both commands print nothing when the manual is clean. `scripts/build_docs_more.sh OUT_DIR` writes
`OUT_DIR/texinfo/index.html` and `OUT_DIR/texinfo/c3l.info`, and fails on any warning.