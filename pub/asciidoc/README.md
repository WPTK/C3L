# AsciiDoc

`c3l.adoc` is the specification as an AsciiDoc article.

Build to HTML5 (Asciidoctor 2.0.26, Ruby):

```sh
gem install asciidoctor -v 2.0.26
asciidoctor --failure-level=WARN -b html5 -o c3l.html pub/asciidoc/c3l.adoc
```

`--failure-level=WARN` makes any warning fail the build. The whole set is built and copied to
`OUT_DIR/asciidoc/index.html` by `scripts/build_publishing_formats.sh OUT_DIR asciidoc`.

Computed values are inline passthroughs that become the same span the HTML versions use:

```
+++<span data-check="EXPRESSION">+++TEXT+++</span>+++
```

`tests/test_publishing_numbers.py` evaluates each EXPRESSION against `c3l` and compares it with TEXT.
