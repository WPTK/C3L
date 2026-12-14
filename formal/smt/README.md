# C3L in SMT-LIB 2 (Z3)

Each script states a fact by asserting its **negation** over the integers; the
expected answer is `unsat`. Ranges (scores 1..350) are plain constraints. Every
`(check-sat)` has a `; expect: sat|unsat` comment above it, and `run.sh` runs each
script with Z3 and compares the answers with those comments in order. A few
`sat` checks show a model is not vacuous. Round half up of a / b is
`(2a + b) div (2b)`.

## Run

Needs Z3 (`pip install z3-solver` provides the `z3` command).

```
bash formal/smt/run.sh          # or: Z3=/path/to/z3 bash formal/smt/run.sh
```

Expected: `ok` for all seven files (36 checks). Checked with Z3 5.5.0.

## Scripts

* `01_bands.smt2`: every score 1..350 is in exactly one band and `band` names it;
  band number is 1..5; boundaries 70/71, 140/141, 210/211, 280/281; 0 and 351 are
  in no band.
* `02_parse.smt2`: `parse(serialize(w)) = w` for every score (digits model: 1 to 3
  digits, no leading zero, value 1..350); serialize never writes a leading zero;
  leading-zero, 0, 351 and four-digit inputs are rejected.
* `03_mean.smt2`: for **every** `n >= 1` and `n <= s <= 350 n` the rounded mean
  `s / n` is 1..350 (so any list length); two-score mean valid.
* `04_from_scale.smt2`: for **every** `M > 0` and `0 <= S <= M`,
  `max(1, round(350 S / M))` is 1..350; the floor of 1 is needed; `S = M` gives 350.
* `05_halves.smt2`: no rounded variant lands exactly on a half. Each variant
  (`4w/70`, `2w/70`, `10w/35`, `2w/7`) gives a linear equation with no integer
  solution at all, so the result holds beyond 1..350.
* `06_quarter.smt2`: the quarter-star clamp changes the result exactly for scores
  1..8; quarter units are 1..20; the raw value never exceeds 20.
* `07_roundtrip.smt2`: the round trip is valid; the band changes exactly for
  71-78, 141-148, 211-218, 281-288; a change is always to the band below; the band
  never moves by more than one; quarter units are kept; the naive claim has a
  counterexample (71 returns 70).

The count "exactly 32" is not a separate query here: the changed set is four
ranges of 8, and the equivalence above fixes it. TLA+, Rocq, Isabelle and Dafny
state the count directly.
