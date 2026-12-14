# C3L in DITA

The C3L specification as a DITA 1.3 map, `c3l.ditamap`, with topics in `topics/`:

| Kind      | Topics |
| --------- | ------ |
| concept   | introduction, terminology, scores and bands, input methods, the quiz, serialization, conversion, rounded variants, worked examples, conformance |
| reference | the band table, the ABNF grammar, the common scales, the programming interface |
| task      | find the band, serialize, parse, aggregate, convert to and from a scale, the four rounded variants (the algorithms are the task steps) |

Every computed number is marked with a `c3l-check` processing instruction placed directly before
the element that holds it, for example `<?c3l-check band(70)?><ph>Poor</ph>`.
`tests/test_docs_more_numbers.py` evaluates each expression against the reference implementation
(`src/c3l`). The ABNF and IDL code blocks are compared with `grammar/c3l.abnf` and
`idl/c3l.webidl`.

## Validate

Each file has a DITA 1.3 DOCTYPE. With the [DITA Open Toolkit](https://www.dita-ot.org/) (release
zip, needs Java 17 or later) unpacked in `$DITA_OT`:

    XML_CATALOG_FILES=$DITA_OT/catalog-dita.xml xmllint --huge --noout --valid docs/dita/topics/*.dita docs/dita/c3l.ditamap

## Build HTML5

    $DITA_OT/bin/dita --input docs/dita/c3l.ditamap --format html5 --output out --processing-mode=strict

`--processing-mode=strict` makes the toolkit stop on any DITA error. The toolkit runs in CI (the
workflow `.github/workflows/docs-more.yml` downloads the release zip). `scripts/build_docs_more.sh
OUT_DIR` writes `OUT_DIR/dita/index.html`.