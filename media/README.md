# C3L in other media

Ten renderings of the standard, one folder each. Every artifact is made by a stdlib-only
Python script from the reference implementation in `src/c3l`, and every artifact is checked by
a real tool in CI (`.github/workflows/media.yml`). Nothing here is typed by hand.

| Folder | Medium | Checked with |
| --- | --- | --- |
| `table/` | CSV of all 350 scores, and the regular expression for valid serializations | Python `re`, `grep -E`, Node |
| `fsm/` | The strict parser as a finite automaton in Graphviz DOT | `dot`, a DOT walker |
| `html-css/` | A calculator in HTML and CSS, no script | Chromium through Playwright |
| `chart/` | A printable one-page conversion chart, SVG and PDF | SVG parsing, `rsvg-convert`, `pdfinfo` |
| `qr/` | A QR code whose text is the serialization | `qrencode`, `zbarimg` |
| `music/` | A LilyPond score for a given score | `lilypond` |
| `openscad/` | A 3D model of a slider with a marker | `openscad` |
| `units/` | GNU `units` definitions for the linear conversions | `units` |
| `font/` | An OpenType font that sets "N/350" as stars | `fontTools`, `hb-shape` |
| `esolang/` | Brainfuck, Shakespeare and INTERCAL programs that print the band | `beef`, `shakespeare`, `ick` |

Build everything, and write the viewable outputs to `OUT_DIR/media/<item>/`:

    scripts/build_media.sh OUT_DIR [item ...]

`python -m pytest` checks that every committed generated file is exactly what its generator
writes. Binary outputs (PDF, PNG, STL, the font) are not committed; they are built from the
sources. WPTK. MIT license.
