# C3L in Clingo (Answer Set Programming)

`c3l.lp` derives the bands, the quarter units, the round trip and the serialization for scores 1..350. Each file in `facts/` states one fact as a `violation` that would be derived from a counterexample, followed by `:- not violation.`, so the program is SATISFIABLE if and only if the fact is false. `run_checks.py` runs each file and requires UNSATISFIABLE.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | Exhaustive over 1..350 (`facts/p1_one_band.lp`): expected UNSATISFIABLE. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | Ground facts (`facts/p2_boundaries.lp`): expected UNSATISFIABLE. |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | Exhaustive over 1..350 and every digit string of length 1..3 (`facts/p3_parse_serialize.lp`). |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | Exhaustive for n = 1..20 scores and every sum n..350n, which includes every pair (`facts/p4_mean.lp`). Not for larger n. |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | Exhaustive for M = 1..100 and S in 0..M (`facts/p5_from_scale.lp`). |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | Exhaustive over 1..350 (`facts/p6_no_half.lp`). |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | Exhaustive over 1..350 (`facts/p7_clamp.lp`). |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | Exhaustive over 1..350 (`facts/p8_round_trip.lp`), including the exact change set, the band below, and the count 32. `run_checks.py` also prints the answer set of changed scores from `facts/count_changed.lp` and checks it is exactly the 32. |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

`pip install clingo==5.8.3`.

## Run

```
python verify/clingo/run_checks.py
# one fact by hand:
python -m clingo verify/clingo/c3l.lp verify/clingo/facts/p8_round_trip.lp
```

## Notes

Two controls are expected to be SATISFIABLE: `facts/witness_naive_round_trip.lp` (71 changes band and returns 70) and `facts/negative_control.lp` (a deliberately false claim, "the band of 70 is 2"), which shows the violation scheme can fire. Clingo is a finite-domain tool; none of this is a proof for unbounded inputs.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
