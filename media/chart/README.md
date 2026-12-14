# Conversion chart

`c3l-chart.svg` is a one-page US Letter chart: the five bands, a 350-tick ruler, and aligned
5-star, 10-point and 100-point rulers. All four rulers map a value `v` on a scale with maximum
`M` to `x = 25 + 1050 * v / M`, so score 70, 1 star, 2 on the 10-point scale and 20 on the
100-point scale sit on one vertical line. Score `n` is at `x = 25 + 3n`.

Regenerate: `python media/chart/generate.py`. PDF (not committed):

    rsvg-convert -f pdf -o c3l-chart.pdf media/chart/c3l-chart.svg

Check: `python media/chart/check.py` parses the SVG and compares every tick with exact
arithmetic: 350 score ticks, 21 star ticks, 101 ten-point ticks, 101 hundred-point ticks, and
the band blocks. The build script also confirms the PDF has one page.

The check proves positions in the SVG, not how a printer scales the page.
