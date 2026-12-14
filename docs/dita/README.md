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
zip, needs Java 17 or later) unpacked in `$DITA_OT`, validate each file with the DITA 1.3 RELAX NG
schemas (the `rng` directory of the toolkit's `org.oasis-open.dita.v1_3` plugin). The schema is
named after the root element: `map.rng`, `concept.rng`, `reference.rng` or `task.rng`. The DOCTYPE
line is left out for this check:

    sed '/^<!DOCTYPE /d' docs/dita/topics/parse.dita > /tmp/parse.dita
    jing $DITA_OT/plugins/org.oasis-open.dita.v1_3/rng/technicalContent/rng/task.rng /tmp/parse.dita

The build script does this for every file. The DTD route also works where libxml2 allows it:
`XML_CATALOG_FILES=$DITA_OT/catalog-dita.xml xmllint --noout --valid FILE`.

## Build HTML5

    $DITA_OT/bin/dita --input docs/dita/c3l.ditamap --format html5 --output out --processing-mode=strict

`--processing-mode=strict` makes the toolkit stop on any DITA error. The toolkit runs in CI (the
workflow `.github/workflows/docs-more.yml` downloads the release zip). `scripts/build_docs_more.sh
OUT_DIR` writes `OUT_DIR/dita/index.html`.