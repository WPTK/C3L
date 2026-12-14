# C3L in Rocq (Coq)

`C3L.v` defines C3L over `Z` with explicit integer formulas and proves each fact.
There is no `Admitted`, no `Axiom` and no `Parameter`. The file ends with
`Print Assumptions` for every theorem; each must print
`Closed under the global context`. Round half up of a / b is `(2a + b) / (2b)`.

## Run

Needs Rocq 9.x or Coq 8.12 or later (the file uses only `ZArith`, `Lia` and `List`).

```
cd formal/rocq
rocq compile C3L.v      # Rocq 9; with Coq 8.x use: coqc C3L.v
```

Expected: no error, and 18 lines `Closed under the global context`.

## Proved for all inputs

* `roundDiv_mean_bounds`: for every `n >= 1` and `n <= s <= 350 n`, the rounded
  mean `s / n` is 1..350.
* `aggregate_valid`: the rounded mean of any non-empty list of valid scores is a
  valid score (induction in `sumZ_bounds`, then `roundDiv_mean_bounds`).
* `aggregate2_valid`: the rounded mean of two valid scores is valid (`lia`).
* `fromScale_valid`: `from_scale` is valid for every `M > 0` and `0 <= S <= M`.
* `every_score_in_exactly_one_band`, `no_exact_halves`, `clamp_changes_exactly_1_to_8`,
  `quarter_units_in_range`, `round_trip_valid`, `band_changes_exactly_on_32_scores`,
  `change_is_to_the_band_below`, `round_trip_band_within_one`,
  `round_trip_keeps_quarter_units`: linear integer arithmetic with `div` and `mod`
  by constants, proved by the tactic `zl` (`Z.to_euclidean_division_equations; lia`), with no case
  enumeration. They are stated for the scores 1..350.

## Proved by computation over the scores

* `band_boundaries`, `naive_round_trip_fails`: `reflexivity` on concrete values
  (70/71, 140/141, 210/211, 280/281; 71 returns 70, one band lower).
* `zero_and_351_invalid`: 0 and 351 are not valid and are in no band.
* `parse_serialize`: `vm_compute` over every score 1..350 (digits model: 1 to 3
  digits, no leading zero, value 1..350).
* `band_change_count`: `vm_compute` counts exactly 32 scores whose band changes.

## Status

Compiled with Coq 8.12.2 on Linux (WSL, from conda-forge): no errors, 18 lines
`Closed under the global context`. Also built in CI with the Coq that apt installs
on `ubuntu-latest`; see the pull request for the run.
