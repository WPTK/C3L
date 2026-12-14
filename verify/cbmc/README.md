# C3L in CBMC

`c3l.h` has the functions in C; `harnesses.c` has one harness per fact. Inputs are nondeterministic (`nondet_int`) restricted with `__CPROVER_assume` to the stated range; results are checked with `__CPROVER_assert`. Bounds, pointer, signed-overflow and divide-by-zero checks are on.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | Exhaustive for every 32-bit int in 1..350 (bit-precise SAT check), `h_p1_one_band`. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | Ground facts (`h_p2_boundaries`). |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | Exhaustive over 1..350 on real character buffers (`h_p3_parse_serialize`); `h_p3b_parse_canonical` covers every byte string of length 0..7: parse returns 0 or the score whose serialization is that string. |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | Bounded: two scores (every pair), and n up to 1000 scores for every sum (`h_p4_mean_n`). |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | Bounded: every M up to 100,000 and S in 0..M (`h_p5_from_scale`). Not for larger M. |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | Exhaustive over 1..350 (`h_p6_no_half`). |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | Exhaustive over 1..350 (`h_p7_clamp`). |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | Exhaustive over 1..350 (`h_p8_round_trip`); the count is a loop over all 350 scores asserting 32 (`h_p8b_count_32`, unwind 352). |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

Release package `ubuntu-24.04-cbmc-6.11.0-Linux.deb` from github.com/diffblue/cbmc, installed with `apt-get install ./file.deb`. A C compiler must be on PATH.

## Run

```
cd verify/cbmc
cbmc harnesses.c --function h_p1_one_band --unwind 10 --unwinding-assertions --bounds-check --pointer-check --signed-overflow-check --div-by-zero-check
# every harness (each must print VERIFICATION SUCCESSFUL):
bash run_checks.sh
```

## Notes

No harness is a general proof over unbounded integers; each is a bit-precise check over the full stated range. `h_neg_false_claim` asserts the naive claim "the round trip keeps the band"; `run_checks.sh` requires `VERIFICATION FAILED` for it.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
