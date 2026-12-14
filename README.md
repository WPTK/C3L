# C3L

[![CI](https://github.com/WPTK/C3L/actions/workflows/ci.yml/badge.svg)](https://github.com/WPTK/C3L/actions/workflows/ci.yml)

C3L is a rating scale with 350 points. The name is short for CCCL, which is 350 in Roman numerals.
It is also called the 350-star rating system.

## Documents

Every version of C3L, generated from [`site/versions.json`](site/versions.json). The same list is
the index page at <https://wptk.github.io/C3L/>.

<!-- versions:begin -->
| Document | Format | What it is | Where |
| --- | --- | --- | --- |
| The 350-Star Rating System | wptk.org | The original proposal, and the source of truth for the scale | [Published](https://wptk.org/350.html) |
| Specification | Bikeshed | The normative spec, in W3C/WHATWG style | [Published](https://wptk.github.io/C3L/spec/) · [source](spec/c3l.bs) |
| Standard | Metanorma | The spec as an ISO-style standard | [Published](https://wptk.github.io/C3L/metanorma/) · [source](metanorma/c3l.adoc) |
| Language specification | Ecmarkup | The spec in TC39 style, with typed abstract operations | [Published](https://wptk.github.io/C3L/ecmarkup/) · [source](ecmarkup/spec.emu) |
| Internet-Draft | kramdown-rfc | The spec as an IETF Internet-Draft | [Published](https://wptk.github.io/C3L/ietf/draft-wptk-c3l-00.html) · [source](ietf/draft-wptk-c3l-00.md) |
| Specification | ReSpec | The spec in the other W3C spec tool | [Published](https://wptk.github.io/C3L/respec/) · [source](respec/index.html) |
| Enhancement proposal | PEP | The spec in the structure of a Python Enhancement Proposal | [Published](https://wptk.github.io/C3L/pep/) · [source](pep/pep-c3l.rst) |
| Paper | Typst | A short paper; its results are computed from a ratings CSV | [Published](https://wptk.github.io/C3L/paper/c3l.pdf) · [source](paper/c3l.typ) |
| Reference implementation | Python | No dependencies | [source](src/c3l) |
| Test vectors | JSON | Language-neutral inputs and expected outputs | [source](vectors/c3l-vectors.json) |
| Grammar | ABNF | The serialization, as in RFC 5234 | [source](grammar/c3l.abnf) |
| Interface | WebIDL | The `C3LScore` interface | [source](idl/c3l.webidl) |
| Data definition | CDDL | A C3L record, as in RFC 8610 | [source](cddl/c3l.cddl) |
| Record schema | JSON Schema | A C3L record, draft 2020-12 | [source](schema/c3l-record.schema.json) |
| Structured data | JSON-LD | Schema.org `Rating` with `bestRating` 350 and `worstRating` 1 | [source](jsonld) |
| Table | SQL | CHECK constraints, a generated band column and a quarter-star view | [source](sql/c3l.sql) |
| Ratings validator | Python | Checks a `ratings.csv` export | [source](scripts/validate_ratings.py) |
| Model | Alloy | Bands and the quarter-star round trip, checked by the Alloy analyzer | [source](alloy/c3l.als) |
| Proofs | Lean 4 | Machine-checked proofs of the scale's properties | [source](lean/C3L.lean) |
| Implementation | JavaScript | ES module with TypeScript declarations, for browsers and Node | [source](impl/js) |
| Implementation | Rust | Crate with no dependencies | [source](impl/rust) |
| Implementation | Go | Module using only the standard library | [source](impl/go) |
| Implementation | C | C11, integer arithmetic only | [source](impl/c) |
| Module | ASN.1 | Constrained INTEGER (1..350), with DER and UPER encodings | [source](schemas/asn1/c3l.asn) |
| Messages | Protocol Buffers | proto3 messages; ranges are documented, not enforced | [source](schemas/protobuf/c3l/v1/c3l.proto) |
| Schema | XML Schema | Restricted simple types for the score and serialization | [source](schemas/xsd/c3l.xsd) |
| Schema | RELAX NG and Schematron | Grammar plus rules that the band agrees with the score | [source](schemas/relaxng) |
| Module | YANG | YANG 1.1 with range, pattern and must statements | [source](schemas/yang/c3l-rating.yang) |
| Schema | Avro | Avro schema and IDL; ranges are documented, not enforced | [source](schemas/avro) |
| API description | OpenAPI | A small read-only ratings API | [source](schemas/openapi/c3l-ratings.yaml) |
| Schema | GraphQL | SDL with a C3LScore scalar and a Band enum | [source](schemas/graphql/c3l.graphql) |
| Proofs | Why3 | General SMT proofs, including the mean of any number of scores | [source](verify/why3/c3l.mlw) |
| Proofs | SPARK Ada | Contracts proved by GNATprove | [source](verify/spark) |
| Proofs | Agda | Every fact decided by computation over all scores | [source](verify/agda/C3L.agda) |
| Model check | CBMC | Bit-precise bounded model checking of the C functions | [source](verify/cbmc) |
| Model check | Kani | Bit-precise model checking of the Rust functions and parser | [source](verify/kani) |
| Logic program | clingo | Answer set programming: each fact as an unsatisfiable violation | [source](verify/clingo) |
| Constraint model | MiniZinc | Searches for a counterexample to each fact and finds none | [source](verify/minizinc) |
| Property tests | Hypothesis | Property-based and exhaustive tests of the facts | [source](verify/hypothesis) |
| Article | DocBook | The spec as a DocBook 5.1 article | [source](docs/docbook/c3l.xml) |
| Topic map | DITA | The spec as DITA 1.3 concept, reference and task topics | [source](docs/dita) |
| Document | TEI | The spec as a TEI P5 document | [source](docs/tei/c3l.xml) |
| Manual pages | mdoc | c3l(7) for the standard and c3l(5) for the text format | [source](docs/man) |
| Manual | Texinfo | The spec as a GNU Texinfo manual | [source](docs/texinfo/c3l.texi) |
| Conformance scenarios | Gherkin | The requirements as executable scenarios, run with behave | [source](docs/gherkin) |
| Roman numerals | CCLXVII/CCCL | The score as a fraction over CCCL, with a strict parser | [source](signals/roman) |
| Ancient numerals | Unicode | Babylonian, Egyptian, Mayan, counting-rod, Greek and Suzhou numerals | [source](signals/numerals) |
| Braille | UEB | Unified English Braille as text and a raised-dot SVG | [source](signals/braille) |
| Morse code | WAV | Text, timing units and audio, decoded back from the samples | [source](signals/morse) |
| Telephone tones | DTMF | Keypad tones, decoded with the Goertzel algorithm and multimon-ng | [source](signals/dtmf) |
| Punched card | Hollerith | An IBM 80-column card | [source](signals/punchcard) |
| Paper tape | ITA2 | Five-level Baudot-Murray tape | [source](signals/papertape) |
| Barcodes | Code 128, PDF417, Data Matrix, Aztec | Generated with zint and read back by independent decoders | [source](signals/barcode) |
| Flags | Semaphore and pennants | Flag semaphore positions and signal pennants | [source](signals/semaphore) |
| Displays | Seven-segment and dot matrix | Which segments and dots are lit for each character | [source](signals/sevensegment) |
| Notes | MIDI | The score spelled as pitches, then one note for the band | [source](signals/midi) |
| Tap code | Knocks | The 5 by 5 knock code, extended for digits and the slash | [source](signals/tapcode) |
| Model | Smithy | Smithy 2.0 shapes with range and pattern traits | [source](lang/smithy) |
| Definitions | CUE | Constraints and the full set of operations in CUE | [source](lang/cue) |
| Module | Pkl | Constrained types and functions, with tests | [source](lang/pkl) |
| Policy | Rego | Open Policy Agent rules with tests | [source](lang/rego) |
| Schema | LinkML | LinkML schema with rules that the band agrees with the score | [source](lang/linkml) |
| Model | TypeSpec | TypeSpec scalars and models, compiled to JSON Schema | [source](lang/typespec) |
| Contracts | Nickel | Nickel contracts and functions | [source](lang/nickel) |
| Schema | KCL | KCL schema with check blocks | [source](lang/kcl) |
| Library | Jsonnet | The operations as a Jsonnet library | [source](lang/jsonnet) |
| Expressions | CEL | Common Expression Language checks, run with cel-go | [source](lang/cel) |
| Rules | Schematron | ISO Schematron rules over an XML rating | [source](lang/schematron) |
| Table schema | Frictionless | Table Schema for ratings in CSV | [source](lang/frictionless) |
| Document | AsciiDoc | The spec in AsciiDoc | [source](pub/asciidoc/c3l.adoc) |
| Book | EPUB | The spec as an EPUB 3 book that passes EPUBCheck | [source](pub/epub) |
| Article | JATS | The spec in the Journal Article Tag Set | [source](pub/jats/c3l.xml) |
| Model act | Akoma Ntoso | The spec as legal XML, written as model text with numbered sections | [source](pub/akn/c3l-act.xml) |
| Request for implementation | SRFI-style | An SRFI-style document with a Scheme implementation and tests | [source](pub/srfi) |
| Documentation | Sphinx | A Sphinx project whose examples run as doctests | [source](pub/sphinx) |
| Document | Org-mode | The spec in Org-mode with executable source blocks | [source](pub/org/c3l.org) |
| Improvement proposal | EIP-style | The spec in the structure of an Ethereum Improvement Proposal | [source](pub/eip/eip-0.md) |
| Paper | groff ms | The spec in the classic Unix paper macros | [source](pub/groff-ms/c3l.ms) |
| Document | SGML | The spec in SGML with its own DTD | [source](pub/sgml) |
| Header field | HTTP | A C3L-Score structured field | [source](carriers/protocol/http-header) |
| URI scheme | c3l: | A c3l: URI scheme template, not registered | [source](carriers/protocol/uri-scheme) |
| Media type | application/c3l+json | A media type template, not registered | [source](carriers/protocol/media-type) |
| Record | DNS TXT | A TXT record convention | [source](carriers/protocol/dns-txt) |
| Markup | HTML meta, microdata, RDFa | Carrying a score in a web page | [source](carriers/protocol/html) |
| Feed element | Atom and RSS | A c3l:score extension element | [source](carriers/protocol/feed) |
| Metadata | XMP | Image and PDF metadata, written and read with ExifTool | [source](carriers/protocol/xmp) |
| Tags | ID3 and Vorbis | Audio file tags | [source](carriers/protocol/audio) |
| Properties | iCalendar and vCard | Calendar and contact properties | [source](carriers/protocol/calendar) |
| Trailer | Git | A commit trailer and a notes convention | [source](carriers/protocol/git) |
| Procedure | Dice | Drawing a uniformly random score with a d10, a d7 and a d5 | [source](carriers/procedure/dice) |
| Procedure | Playing cards | Drawing a uniformly random score from a deck | [source](carriers/procedure/cards) |
| Slide rule | SVG | A printable linear and circular slide rule | [source](carriers/procedure/slide-rule) |
| Lookup wheel | SVG | A printable wheel that shows the band | [source](carriers/procedure/volvelle) |
| Turing machine | State table | A 19-state machine that halts with the band | [source](carriers/machine/turing) |
| Lambda calculus | Church numerals | Validate and band with no primitives | [source](carriers/machine/lambda) |
| Counter machine | Program | A register machine that computes the band | [source](carriers/machine/counter) |
| Project | Scratch | A Scratch block that reports the band | [source](carriers/machine/scratch) |
| Vocabulary | RDF and OWL | An OWL vocabulary aligned to Schema.org | [source](rdf/c3l.ttl) |
| Concept scheme | SKOS | The five bands as a SKOS scheme | [source](rdf/bands.skos.ttl) |
| Shapes | SHACL | Shapes that validate a rating graph | [source](rdf/shapes.ttl) |
| Queries | SPARQL | Band, aggregate and mismatch queries | [source](rdf/queries) |
| Specification | TLA+ | The facts as invariants, checked by TLC | [source](formal/tla/C3L.tla) |
| Proofs | Rocq | Machine-checked proofs in Rocq (Coq) | [source](formal/rocq/C3L.v) |
| Proofs | Isabelle/HOL | A checked Isabelle theory | [source](formal/isabelle/C3L.thy) |
| Verified program | Dafny | Functions with contracts and lemmas, verified by Dafny | [source](formal/dafny/C3L.dfy) |
| Scripts | SMT-LIB | Each fact as an unsatisfiable query for Z3 | [source](formal/smt) |
| Lookup table | CSV and regex | All 350 scores, and one regular expression tested in three engines | [source](media/table) |
| State machine | Graphviz | The strict parser as a finite automaton | [source](media/fsm) |
| Calculator | HTML and CSS | A calculator with no script | [source](media/html-css) |
| Conversion chart | SVG and PDF | A printable one-page chart with aligned rulers | [source](media/chart) |
| QR code | QR | The serialization as a QR payload, encoded and read back | [source](media/qr) |
| Sheet music | LilyPond | A score for a score: the band as a pitch | [source](media/music) |
| Slider | OpenSCAD | A 3D model of a 350-tick ruler with a marker | [source](media/openscad) |
| Unit definitions | GNU units | The linear conversions as a units file | [source](media/units) |
| Font | OpenType | A font whose ligatures turn the serialization into stars | [source](media/font) |
| Programs | Brainfuck, Shakespeare, INTERCAL | Three programs that print the band | [source](media/esolang) |
| Implementation | Ada | A range type holds the score | [source](classic/ada) |
| Implementation | Pascal | Free Pascal unit with a subrange type | [source](classic/pascal) |
| Implementation | ALGOL 68 | For Algol 68 Genie | [source](classic/algol68) |
| Implementation | REXX | For Regina REXX | [source](classic/rexx) |
| Implementation | Erlang | Binary pattern matching for the parser | [source](classic/erlang) |
| Implementation | Elixir | An Elixir module | [source](classic/elixir) |
| Implementation | jq | A jq library that reads the vectors directly | [source](classic/jq) |
| Implementation | Nix | The scale as pure Nix functions | [source](classic/nix) |
| Implementation | WebAssembly | The integer functions in WebAssembly text format | [source](classic/wat) |
| Implementation | x86-64 assembly | NASM routines with a C driver | [source](classic/nasm) |
| Circuit | VHDL | A combinational band decoder, simulated with GHDL | [source](classic/vhdl) |
| Circuit | Verilog | The same circuit, simulated with Icarus Verilog | [source](classic/verilog) |
| Implementation | COBOL | GnuCOBOL, free format | [source](impl/cobol) |
| Implementation | Fortran | Fortran 2008, integer kinds only | [source](impl/fortran) |
| Implementation | J | An array language of the APL family | [source](impl/j) |
| Implementation | Prolog | SWI-Prolog, with the parser as a grammar | [source](impl/prolog) |
| Implementation | Forth | For Gforth | [source](impl/forth) |
| Implementation | awk | POSIX awk, tested under gawk and mawk | [source](impl/awk) |
| Script | sed | Validates a serialization and prints the band, with regular expressions only | [source](impl/sed) |
| Workbook | Spreadsheet formulas | Formulas for Excel and LibreOffice, recalculated in CI | [source](impl/spreadsheet) |
| Program | PostScript | Computes and typesets a conversion chart | [source](impl/postscript) |
<!-- versions:end -->

Every number in every document is checked against the reference implementation by the test suite
in [`tests/`](tests/).

## The scale

A C3L score is a whole number from 1 to 350. 0 is not a score, and scores never have decimals.
A score is written as `267/350`.

| Band      | Scores     | In short                                         |
| --------- | ---------- | ------------------------------------------------ |
| Poor      | 1 to 70    | Significant flaws; made you question life choices |
| Fair      | 71 to 140  | Below average, yet still weirdly charming        |
| Average   | 141 to 210 | The oatmeal of ratings: filling but forgettable  |
| Good      | 211 to 280 | Genuinely enjoyable; would probably recommend    |
| Excellent | 281 to 350 | Made you feel like you discovered gravity        |

"Round" always means round half up: 262.5 becomes 263. An average of several scores is rounded to
a whole score the same way.

## Worked example: 267

267 is in the Good band and is written `267/350`.

| Scale                          | Formula       | 267 is |
| ------------------------------ | ------------- | ------ |
| 5-star                         | W ÷ 70        | 3.81   |
| 10-point                       | W ÷ 35        | 7.63   |
| 100-point                      | W ÷ 3.5       | 76.29  |
| Percentage                     | W ÷ 3.5       | 76.29% |
| 4.0 scale                      | W ÷ 87.5      | 3.05   |
| 3-star                         | 3 × W ÷ 350   | 2.29   |
| 5-star, half-stars             | rounded to 0.5 | 4.0   |
| 5-star, quarter-stars          | rounded to 0.25, kept between 0.25 and 5.00 | 3.75 |
| 10-point, one decimal          | rounded to 0.1 | 7.6   |
| 100-point, integer             | rounded to 1  | 76     |

Going the other way, a value S on a scale with maximum M becomes W = 350 × (S ÷ M), rounded half
up, and never less than 1. So 7.5 out of 10 is 262.5, which becomes 263.

## Using the reference implementation

```python
import c3l

c3l.validate(267)          # 267 (raises c3l.C3LError for 0, 351, 267.5, ...)
c3l.band(267)              # 'Good'
c3l.serialize(267)         # '267/350'
c3l.parse("267/350")       # 267
c3l.aggregate([267, 280])  # 274 (the mean is 273.5)
c3l.to_scale(267, 5)       # Fraction(267, 70), exact
c3l.to_fixed(c3l.to_scale(267, 5), 2)  # '3.81'
c3l.from_scale("7.5", 10)  # 263
c3l.half_stars(267)        # Fraction(4, 1)
c3l.quarter_stars(267)     # Fraction(15, 4), which is 3.75
c3l.ten_point(267)         # Fraction(38, 5), which is 7.6
c3l.hundred_point(267)     # 76
```

Results that can have decimals come back as exact `Fraction` values. Use `to_fixed(value, places)`
to print them.

## Building locally

Tests (Python 3.11 or later). They need only pytest, and they check every number in every
document against the reference implementation:

```sh
pip install pytest
python -m pytest
```

The Bikeshed spec and the site index:

```sh
pip install bikeshed
bikeshed update
mkdir -p _site/spec && cp -r site/. _site/
bikeshed --die-on=warning spec spec/c3l.bs _site/spec/index.html
```

Each other version has a README in its own folder with its build command, and a script in
`scripts/` that builds it into `_site/`. The `spec` and `formal` jobs in
[`.github/workflows/ci.yml`](.github/workflows/ci.yml) are the full recipe: they install each
tool, run every build and publish `_site/` to GitHub Pages on each push to `main`. On Windows, set
`PYTHONUTF8=1` before running Bikeshed.

To add a version, add it to `site/versions.json` and run `python scripts/build_index.py`, which
rewrites the index page and the table above.

Workflow actions are pinned in `.github/workflows/actions.lock`; after editing a workflow, run
`gh actions-lock` (from the [gh-actions-lock](https://github.com/github/gh-actions-lock) extension).

## License

[MIT](LICENSE)
