# SGML

`c3l.sgm` is the specification as an SGML document (ISO 8879) with its own small DTD, `c3l.dtd`, and
SGML declaration, `c3l.decl`. The DTD uses omitted end tags for list items, table rows and similar
elements, in the manner of ISO 8879.

```sh
cd pub/sgml
onsgmls -s c3l.decl c3l.sgm        # OpenSP 1.5.2; no output means valid
```

Computed values: `<chk expr="EXPRESSION">TEXT</chk>`, an element of the DTD. The ABNF is a
`codeblock`, whose content is declared `CDATA`. `tests/test_publishing_numbers.py` checks both.
