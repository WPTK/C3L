# Akoma Ntoso 3.0

`c3l-act.xml` states the standard as an act with numbered sections, as OASIS LegalDocML
(Akoma Ntoso 3.0) markup. It is model text: the metadata sets `FRBRname` to "C3L model text", marks
the work as neither prescriptive nor authoritative, and the preface says that it is not legislation
and not in force anywhere. The country code `zz` is a user-assigned code, not a real jurisdiction.

```sh
python3 scripts/fetch_pinned.py https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part2-specs/schemas \
    pub/akn/xsd.sha256 xsd-dir
sed "s/@BUILD_DATE@/$(date -u +%Y-%m-%d)/g" pub/akn/c3l-act.xml > c3l-act.dated.xml
xmllint --noout --schema xsd-dir/akomantoso30.xsd c3l-act.dated.xml
```

The three FRBR dates are required by the schema. The source holds the placeholder `@BUILD_DATE@`,
and the build writes the date of the build (or `SOURCE_DATE_EPOCH`) into the copy it validates.

The schema (`akomantoso30.xsd`, with `xml.xsd`) is not copied into the repository; `xsd.sha256` pins
the two files and `scripts/fetch_pinned.py` downloads them. License of what is fetched: the OASIS
Akoma Ntoso schema is provided under the Creative Commons Attribution 4.0 license (stated in the
file header), and `xml.xsd` is the W3C XML namespace schema.

Computed values are `<inline name="check" title="EXPRESSION">TEXT</inline>`, checked by
`tests/test_publishing_numbers.py`.
