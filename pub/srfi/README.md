# SRFI-style document

`srfi-style-c3l.html` follows the structure of a Scheme Request for Implementation: title, author,
status, abstract, rationale, specification, implementation, acknowledgements and copyright (the MIT
text). It is SRFI-style only: it has no number and has not been submitted to the SRFI process.

The sample implementation is an R7RS library, `c3l.sld`. It uses exact arithmetic and returns `#f`
for failure. `test-c3l.scm` runs it against the shared test vectors, as Scheme data in
`c3l-vectors.scm`. That file is generated from `vectors/c3l-vectors.json` and checked in;
`tests/test_publishing_numbers.py` fails if it is out of date.

```sh
python3 pub/srfi/generate_scheme_vectors.py            # regenerate c3l-vectors.scm
python3 pub/srfi/generate_scheme_vectors.py --check    # exit 1 if it is out of date
chibi-scheme -I pub/srfi pub/srfi/test-c3l.scm pub/srfi/c3l-vectors.scm    # chibi-scheme 0.12 (0.9.1 also passes)
java -jar vnu.jar pub/srfi/srfi-style-c3l.html                             # Nu HTML Checker 26.12.12
```

The library listed in the page is the text of `c3l.sld`; a test checks that the two are identical.
Computed values are `<span data-check="EXPRESSION">TEXT</span>`.
