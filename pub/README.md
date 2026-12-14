# Publishing formats

The C3L specification (`spec/c3l.bs`) written out in ten publishing formats, one folder each. Each
folder has its own README with the build command. The text is the same in all of them: terminology,
valid scores, the five bands, input methods, the non-normative quiz, serialization (with the ABNF
and the parsing algorithm), aggregation, conversion to and from other scales, the four rounded
variants, worked examples and conformance. The Bikeshed source in `spec/` is the normative one; if
a document here disagrees with it, the document is wrong.

| Folder | Format | Checked with |
| --- | --- | --- |
| `asciidoc/` | AsciiDoc | Asciidoctor 2.0.26, `--failure-level=WARN` |
| `epub/` | EPUB 3 | EPUBCheck 5.4.0, warnings fail |
| `jats/` | JATS 1.3 article | `xmllint --valid` against the pinned archiving DTD |
| `akn/` | Akoma Ntoso 3.0 act | `xmllint --schema` against the pinned OASIS XSD |
| `srfi/` | SRFI-style, with an R7RS sample | Nu HTML Checker 26.12.12, chibi-scheme 0.12 |
| `sphinx/` | Sphinx (reStructuredText) | `sphinx-build -W`, doctests |
| `org/` | Org mode | Emacs in batch mode, Babel blocks run |
| `eip/` | EIP-style | eipw 0.11.0 |
| `groff-ms/` | groff `ms` paper | `groff -ww`, no output on stderr |
| `sgml/` | SGML with its own DTD | OpenSP `onsgmls -s` |

## Build everything

```sh
scripts/build_publishing_formats.sh OUT_DIR            # all ten
scripts/build_publishing_formats.sh OUT_DIR epub sgml  # some
```

The script has one function per format and writes `OUT_DIR/<format>/`. The tools have to be on the
PATH (see each README); EPUBCheck, the Nu HTML Checker, the JATS DTD and the Akoma Ntoso schema are
downloaded by the script into `OUT_DIR/.tools` and checked against a pinned SHA-256. The workflow
`.github/workflows/publishing-formats.yml` installs the tools and runs one job per format.

## Computed numbers

Every number that follows from the arithmetic (band ranges, the conversions of 267, the rounded
variants, round trips, aggregates, the clamp range) is marked in each document in a way that suits
the format, and `tests/test_publishing_numbers.py` checks each one against `c3l`. Each README names
its marker. The test also checks that the ABNF in every document is identical to
`grammar/c3l.abnf`.

## Dates

No date is written by hand. Three formats require one: the EPUB modification time, the Akoma Ntoso
FRBR dates and the EIP `created` header. The build writes them from `SOURCE_DATE_EPOCH`, or from the
clock when it is not set. The sources hold the placeholder `@BUILD_DATE@` (Akoma Ntoso, EIP) or no
date at all (EPUB).

## License

MIT, as the rest of the repository. The JATS DTD and the Akoma Ntoso schema are not copied into the
repository; see `jats/README.md` and `akn/README.md` for their licenses.
