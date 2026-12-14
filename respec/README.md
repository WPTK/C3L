# ReSpec

`index.html` is the C3L specification as a [ReSpec](https://respec.org/docs/) source document, with
`specStatus: "unofficial"`. It loads ReSpec from the W3C CDN, so opening the file in a browser
renders it.

Build a static copy, from the repository root:

```sh
scripts/build_docs_ietf_respec_pep.sh _site
```

This writes `_site/respec/index.html`. To build the document alone:

```sh
npm install -g respec
respec --haltonerror --haltonwarn --src respec/index.html --out respec-out.html
```

`respec` needs a headless Chromium. Computed values are wrapped as
`<span data-check="EXPRESSION">TEXT</span>`, and `tests/test_document_numbers.py` checks each one
against the reference implementation.
