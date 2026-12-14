# JATS 1.3

`c3l.xml` is the specification as a JATS 1.3 article (Journal Archiving and Interchange Tag Set,
ANSI/NISO Z39.96-2021), valid against the official archiving DTD
(`-//NLM//DTD JATS (Z39.96) Journal Archiving and Interchange DTD v1.3 20210610//EN`).

```sh
python3 scripts/fetch_pinned.py https://jats.nlm.nih.gov/archiving/1.3 pub/jats/dtd.sha256 dtd-dir
cp pub/jats/c3l.xml dtd-dir/
xmllint --noout --valid dtd-dir/c3l.xml        # libxml2
```

The DTD is not copied into the repository. `dtd.sha256` lists the 65 files of the DTD suite that
the archiving DTD needs (its modules, the MathML DTDs and the ISO character entity sets) and the
SHA-256 of each; `scripts/fetch_pinned.py` downloads them from the National Library of Medicine and
refuses a file that does not match.

License of what is fetched: the JATS DTD suite states that it "is in the public domain" (header of
`JATS-archivearticle1-3.dtd`). The suite also holds the W3C MathML DTDs (W3C software and document
license) and the ISO 8879 and ISO 9573-13 entity sets, each under the terms in its own header.

The article has no `pub-date`: the archiving DTD does not require one. Computed values are
`<named-content content-type="check" specific-use="EXPRESSION">TEXT</named-content>`, checked by
`tests/test_publishing_numbers.py`.
