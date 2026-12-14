# Internet-Draft

`draft-wptk-c3l-00.md` is the C3L specification as an Internet-Draft, written in
[kramdown-rfc](https://github.com/cabo/kramdown-rfc). Category: Informational. The author is the
organisation WPTK.

Build, from the repository root:

```sh
scripts/build_docs_ietf_respec_pep.sh _site
```

This writes `_site/ietf/draft-wptk-c3l-00.html` and `.txt`. To build the draft alone:

```sh
kramdown-rfc ietf/draft-wptk-c3l-00.md > draft-wptk-c3l-00.xml
xml2rfc --text --html draft-wptk-c3l-00.xml
```

Needs Ruby (`gem install kramdown-rfc`) and Python (`pip install xml2rfc`). Generated files are not
committed. The date and expiry come from the build day.

Computed values are marked with a `{::comment}@ EXPRESSION{:/comment}` span right after the value.
kramdown drops the span from the output, and `tests/test_document_numbers.py` checks each value
against the reference implementation.

Licence: the repository is MIT-licensed. An Internet-Draft has to carry the IETF Trust boilerplate
that xml2rfc inserts (`ipr: trust200902`), so the built draft states the IETF Trust terms as well.
