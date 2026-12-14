# C3L as manual pages

Two manual pages in `mdoc`:

- `c3l.7`, the standard: terminology, scores and bands, input methods, serialization, aggregation,
  conversion, the rounded variants, the programming interface, worked examples and conformance.
- `c3l.5`, the file format: the "267/350" text form, its serialization and parsing algorithms, the
  ABNF grammar and examples.

Every computed number carries a trailing comment on its line, for example
`... so 70 is Poor. \" c3l-check: band(70) => Poor`. `tests/test_docs_more_numbers.py` evaluates
each expression against the reference implementation (`src/c3l`), compares the result with the text
after `=>`, and checks that the text is on the line. The ABNF and IDL blocks are compared with
`grammar/c3l.abnf` and `idl/c3l.webidl`.

The date of the pages is the `$Mdocdate$` placeholder, so no date is typed by hand.

## Check

    mandoc -T lint -W warning docs/man/c3l.7 docs/man/c3l.5

The command prints nothing when the pages are clean.

## Render

    mandoc -T html docs/man/c3l.7 > out/c3l.7.html
    mandoc -T html docs/man/c3l.5 > out/c3l.5.html
    mandoc -T utf8 docs/man/c3l.7 | less

`scripts/build_docs_more.sh OUT_DIR` writes `OUT_DIR/man/index.html` with both pages.