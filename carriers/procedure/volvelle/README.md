# Lookup wheel (volvelle)

`c3l-volvelle.svg` is a two-part paper wheel in black, white and grey. `volvelle.py` generates it and a test checks that
the committed file is current. Print at 100 % scale on a sheet 200 mm by 100 mm or larger.

## Parts

- **Base disc** (left). The outer ring has a boundary line for every score, longer every 5 and every 10 scores, and a
  label at every fifth score (5, 10, ..., 350). The inner ring holds the five band sectors, each in its own grey and
  named: Poor, Fair, Average, Good, Excellent.
- **Pointer disc** (right), to cut out. It has a black pointer and a window one score wide, both on the same radius. Pin
  its centre over the centre of the base disc.

## Use

Turn the pointer disc until the pointer is over the score on the outer ring. The window lies over the band ring, and
the shade seen in the window, with the name printed in the same sector, is the band of that score.

## Geometry

- Angles run clockwise from the top. Score W takes the cell from `360 (W - 1) / 350` to `360 W / 350` degrees, and its label
  sits at the centre of the cell, at `360 (W - 1/2) / 350` degrees.
- Band k (k = 1 to 5) is the sector from `72 (k - 1)` to `72 k` degrees. This works because 350 scores per full turn and
  70 scores per band give exactly 72 degrees per band, so the band of a score is `ceil(W / 70)`.
- The window is one cell wide, `360 / 350` degrees, centred on the pointer.
- With the pointer on the middle of a score cell (a label, or midway between two boundary lines), the window
  lies inside that cell, and a cell never straddles two bands, so the shade it shows is not ambiguous.

## Check

`check.py` parses the SVG and asserts: one boundary line per cell with the exact angle, 70 labels with the exact cell-centre
angle, five sectors in order with distinct shades whose path endpoints match 72 degree steps, the sector that holds
the centre of every score's cell is the band the reference implementation gives that score, the window is one cell
wide and centred on the pointer, and the pointer tip is at angle 0. Angles must agree to within 0.01 degrees, which
is the limit set by the 3-decimal coordinates.
