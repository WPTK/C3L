# C3L Stars font

A small TrueType font, built by `build.py` with fontTools, that sets the text `N/350` as five
stars to the nearest quarter star. The glyphs are plain outlines computed in the script: the
digits as seven-segment shapes, the slash, and the full, three-quarter, half, quarter and
empty stars. No outline is copied from another font.

The `liga` feature has two lookups. A ligature lookup replaces the glyphs of a valid
serialization with one of 20 placeholder glyphs, one per quarter-star value. A multiple
substitution then replaces the placeholder with five star glyphs: full stars, at most one
partial star, then empty stars. The values come from `c3l.quarter_stars`. Text that is not a
valid serialization is left as digits.

    pip install fonttools
    python media/font/build.py c3l-stars.ttf
    python media/font/check.py c3l-stars.ttf
    python media/font/specimen.py specimen.html

`check.py` shapes all 350 serializations with `hb-shape` and compares the glyph names with the
expected five-star strings, and confirms exactly 20 distinct strings occur. `specimen.py`
writes a page that uses the font. The font is MIT licensed, and its name table says so.

The check proves HarfBuzz shaping. Other layout engines that honour `liga` should agree; they
are not tested. The font is not committed; it is built from this script.
