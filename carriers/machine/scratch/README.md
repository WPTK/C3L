# Scratch 3 project

A Scratch 3 project with a custom block that computes the band.

## Project

- `make_sb3.py` writes `c3l-band.sb3`, a zip that holds `project.json` and one empty vector costume (the project
  schema requires one costume per target). The project is generated, not committed.
- Two variables on the stage: `score` (input) and `result` (output).
- The sprite has the custom block **band of (n)**, which sets `result` as follows:
  `if <<(n) < 1> or <(n) > 350>> or <not <(n) = (round of (n))>> then set result to 0, else set result to (ceiling of ((n) / 70))`.
  So `result` is the band number 1 to 5 for a whole number from 1 to 350, and 0 for anything else.
- The green flag runs `band of (score)`.

Scratch custom blocks cannot report a value, which is why the answer goes into a variable. Scratch numbers are
double-precision floats; a score divided by 70 is either exactly a whole number (a multiple of 70) or is more than
1/70 away from one, so the ceiling is exact.

## Check

`check.py OUT_DIR` builds the file in `OUT_DIR/carriers/` and runs it headlessly under Node with `scratch-vm`
(`npm install scratch-vm`) through `run.js`. For each case the runner sets `score`, sets `result` to -1, presses
the green flag, steps the VM until its threads are done, and reads `result`. It runs every score from 1 to 350
(which includes every band boundary, 70/71, 140/141, 210/211, 280/281, 350), and as invalid inputs 0, 351, 352,
400, 1000, -1, -70, and the non-integers 0.5, 69.5, 70.5, 267.5 and 350.5.

Running scratch-vm without a browser needs one thing: `vm.runtime.currentStepTime` has to be set by hand
(`run.js` sets it to 1000/30 ms), because it is otherwise unset and the sequencer then does no work. It prints a
warning that there is no storage module, because the costume image is not loaded; that does not matter here.
