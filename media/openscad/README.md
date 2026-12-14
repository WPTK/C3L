# Slider model

`slider.scad` is an OpenSCAD model of a physical slider: a base plate with a tick at each of
the 350 scores, a taller tick every 10, a separator every 70, and a marker at `score`. Score
`n` is at `x = n * 0.6` mm, so the ruler is 210 mm long. The model echoes `marker_x`.

    openscad -D score=267 -o slider.stl media/openscad/slider.scad

Regenerate the model: `python media/openscad/generate.py`.

Check: `python media/openscad/check.py` exports STL for scores 1, 70, 71, 267 and 350, reads
the echoed `marker_x` (it must equal `score * 0.6`), reads the STL and confirms the highest
vertices, which belong to the marker alone, are centred at that x, and confirms scores 0 and
351 are rejected. Each export takes about 40 seconds.

It proves where the marker is in the exported mesh. It does not prove the part prints well.
