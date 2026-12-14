# C3L in TEI

The C3L specification as a TEI P5 document: `c3l.xml`, written against the `tei_all` schema.

Every computed number is marked with a `c3l-check` processing instruction placed directly before
the element that holds it, for example `<?c3l-check band(70)?><hi>Poor</hi>`.
`tests/test_docs_more_numbers.py` evaluates each expression against the reference implementation
(`src/c3l`). The ABNF and IDL blocks (`<eg>`) are compared with `grammar/c3l.abnf` and
`idl/c3l.webidl`.

## Validate

`tei_all.rng` is published at
<https://tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng>.

    jing tei_all.rng docs/tei/c3l.xml

## Build HTML5

With the [TEI Stylesheets](https://github.com/TEIC/Stylesheets/releases) (the `tei-xsl` zip) and
Saxon-HE (the stylesheets need XSLT 2.0; Java is required):

    java -cp saxon-he.jar:xmlresolver.jar net.sf.saxon.Transform -s:docs/tei/c3l.xml \
      -xsl:tei-xsl/xml/tei/stylesheet/profiles/default/html5/to.xsl -o:out/index.html

`scripts/build_docs_more.sh OUT_DIR` does this for every format in `docs/` and writes
`OUT_DIR/tei/index.html`.