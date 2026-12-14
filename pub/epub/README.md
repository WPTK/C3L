# EPUB 3

A book with one XHTML content document per section (`content/`), a navigation document
(`content/nav.xhtml`) and a package document that `build_epub.py` writes. The script uses only the
Python standard library.

```sh
python3 pub/epub/build_epub.py c3l.epub
java -jar epubcheck.jar --failonwarnings c3l.epub     # EPUBCheck 5.4.0
```

EPUB 3 requires a `dcterms:modified` time in the package document. It is written at build time, from
`SOURCE_DATE_EPOCH` when that is set, and is not stored in the repository. The book identifier is a
name-based UUID, so it does not change between builds.

`scripts/build_publishing_formats.sh OUT_DIR epub` downloads EPUBCheck (SHA-256 pinned in the
script), builds `OUT_DIR/epub/c3l.epub` and checks it. EPUBCheck reports no errors and no warnings.

Computed values: `<span data-check="EXPRESSION">TEXT</span>`, checked by
`tests/test_publishing_numbers.py`.
