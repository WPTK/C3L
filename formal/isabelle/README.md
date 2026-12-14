# C3L in Isabelle/HOL

`C3L.thy` defines C3L over `int` and proves each fact. `ROOT` declares the session
`C3L` on `HOL`. There is no `sorry`, no `oops` and no `axiomatization`. Round half
up of a / b is `(2a + b) div (2b)`.

## Run

Needs [Isabelle2026](https://isabelle.in.tum.de/) (the Linux tarball bundles its
own Java and Poly/ML).

```
cd formal/isabelle
isabelle build -D .
```

Expected: `Finished C3L` and exit code 0.

## Proved for all inputs

* `round_div_mean_bounds`: for every `n >= 1` and `n <= s <= 350 n`, the rounded
  mean `s / n` is 1..350.
* `sum_list_bounds` and `aggregate_valid`: the rounded mean of any non-empty list
  of valid scores is a valid score (induction on the list).
* `aggregate2_valid`: the rounded mean of two valid scores is valid (`presburger`).
* `from_scale_valid`: `from_scale` is valid for every `M > 0` and `0 <= S <= M`.

## Proved by evaluation over the scores 1..350 (`eval`)

`eval` runs the code generator on a decidable statement for every score. It
trusts the code generator and the ML runtime in addition to the kernel.

* `every_score_in_exactly_one_band`: each score is in exactly one band, and `band` names it.
* `band_boundaries`: 70/71, 140/141, 210/211, 280/281, plus 1 and 350.
* `zero_and_351_invalid`: 0 and 351 are not valid and are in no band.
* `parse_serialize`: parsing the digits of a serialized score gives the score back
  (digits model: 1 to 3 digits, no leading zero, value 1..350).
* `no_exact_halves`: none of the four rounded display variants lands on a half.
* `clamp_changes_exactly_1_to_8`: the quarter-star clamp changes the result exactly for 1..8.
* `quarter_units_in_range`: quarter units are 1..20.
* `naive_round_trip_fails`: 71 returns 70, one band lower.
* `round_trip_valid`: the round trip returns a valid score.
* `band_changes_exactly_on_32_scores` and `band_change_count`: the band changes
  exactly for 71-78, 141-148, 211-218, 281-288, which is 32 scores.
* `change_is_to_the_band_below`: a change is always to the band directly below.
* `round_trip_band_within_one`: the band never moves by more than one.
* `round_trip_keeps_quarter_units`: the quarter units are kept.

## Status

Built with Isabelle2026 on Linux (WSL): `Finished C3L`. Also built in CI; see the
pull request for the run. The CI job downloads the tarball from
`dists.isabelle.cit.tum.de`, the host that `isabelle.in.tum.de/dist/` redirects
to, over HTTPS (the redirect itself points at plain HTTP on port 80, which did not
answer from GitHub runners).
