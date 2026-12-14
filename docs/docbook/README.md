# C3L in DocBook

The C3L specification as a DocBook 5.1 `article`: `c3l.xml`.

Every computed number is marked with a `c3l-check` processing instruction placed directly before
the element that holds it, for example `<?c3l-check band(70)?><literal>Poor</literal>`.
`tests/test_docs_more_numbers.py` evaluates each expression against the reference implementation
(`src/c3l`) and compares the result with the text. The ABNF and IDL blocks are the standalone files
`grammar/c3l.abnf` and `idl/c3l.webidl`; the same test compares them.

## Validate

DocBook 5.1 RELAX NG schema (`docbook.rng`, from the
[OASIS DocBook 5.1 release](https://docs.oasis-open.org/docbook/docbook/v5.1/os/docbook-v5.1-os.zip),
`schemas/rng/docbook.rng`):

    jing docbook.rng docs/docbook/c3l.xml

## Build HTML

With the [DocBook XSL stylesheets](https://github.com/docbook/xslt10-stylesheets) for DocBook 5
(Debian and Ubuntu: `docbook-xsl-ns`) and `xsltproc`:

    xsltproc -o out/index.html /usr/share/xml/docbook/stylesheet/docbook-xsl-ns/xhtml5/docbook.xsl docs/docbook/c3l.xml

`scripts/build_docs_more.sh OUT_DIR` does this for every format in `docs/` and writes
`OUT_DIR/docbook/index.html`.