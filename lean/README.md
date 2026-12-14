# C3L in Lean 4

Machine-checked proofs of properties of the C3L scale. The model is in `C3L.lean`,
over `Nat`, with explicit integer formulas. Round half up of a / b is
`(2 * a + b) / (2 * b)`. There are no dependencies (no Mathlib, no Batteries), no
`sorry` and no `axiom`. The toolchain is pinned in `lean-toolchain` to
`leanprover/lean4:v4.15.0`.

## Build

```
cd lean
lake build
```

Needs [elan](https://github.com/leanprover/elan), which fetches the pinned toolchain.

## Theorems

Theorems marked (native) are proved by `native_decide` on a Bool-valued checker
over every case. `native_decide` trusts the Lean compiler and evaluator in addition
to the kernel. The others use `decide`, `omega` or induction only.

* `zero_and_351_invalid`: 0 and 351 are not valid scores.
* `every_score_in_exactly_one_band` (native): every valid score is in exactly one
  band, and `band` names that band.
* `band_boundaries`: the boundaries are 70/71, 140/141, 210/211 and 280/281
  (also 1 and 350).
* `parse_serialize` (native): parsing the serialized form of any valid score gives
  the score back.
* `aggregate2_valid` (native): the rounded mean of any two valid scores is a valid score.
* `sumList_ge`, `sumList_le`, `roundDiv_mean_bounds`, `aggregate_valid`: the rounded
  mean of any non-empty list of valid scores is a valid score (general proof, no
  `native_decide`).
* `fromScale_valid` (native): `from_scale` returns a valid score for every maximum
  1 to 100 and every value from 0 to the maximum.
* `no_exact_halves` (native): for scores 1 to 350, none of the four rounded
  variants (quarter-star, half-star, one-decimal 10-point, integer 100-point) lands
  exactly on a half.
* `clamp_changes_exactly_1_to_8` (native): the quarter-star clamp changes the
  result exactly for scores 1 to 8.
* `quarter_units_in_range` (native): quarter units are 1 to 20.
* `naive_round_trip_fails`: score to quarter stars to score does not always keep the
  band. 71 returns 70, which is Poor, not Fair.
* `round_trip_valid` (native): the round trip returns a valid score.
* `band_changes_exactly_on_32_scores` and `band_change_count` (native): the band
  changes for exactly 32 scores, 71 to 78, 141 to 148, 211 to 218 and 281 to 288.
* `round_trip_band_within_one` (native): the band never moves by more than one.
* `round_trip_distance_le_17` (native): the score moves by at most 17 points (the
  maximum is at score 1, which returns 18).
* `round_trip_distance_le_9_from_9` (native): from score 9 up, it moves by at most 9.
* `round_trip_keeps_quarter_units` (native): converting the returned score gives the
  same quarter units.

## Run

Command and output on Windows, Lean 4.15.0:

```
> lake build
✔ [2/3] Built C3L
Build completed successfully.
```
