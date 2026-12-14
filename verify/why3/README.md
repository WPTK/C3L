# C3L in Why3

`c3l.mlw` is a WhyML module with the functions and lemmas. `why3 prove` hands every lemma to Z3 (required); Alt-Ergo is also run when installed.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | General proof (SMT, linear arithmetic), for every integer W in range. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | General proof (ground facts). |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | General proof over the digit-string model (length, three digits). |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | General proof for every n >= 1 and every sum n <= s <= 350 n (`mean_valid`); the two-score case is also a lemma. |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | General proof for every M >= 1 and 0 <= S <= M, no bound on M (`from_scale_valid`). |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | General proof for every W in 1..350 (modular arithmetic, SMT). |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | General proof for every W in 1..350. |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | General proof for every W in 1..350; the count 32 is a proved postcondition of a loop (`count_changed`) with the closed-form invariant `cnt`. |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

`apt-get install why3=1.8.2-3build1 z3=4.13.3-1build1` (the Ubuntu release used by `ubuntu-latest` in CI), then `why3 config detect`. Alt-Ergo is not packaged there; `run_checks.sh` also runs it when it is installed.

## Run

```
cd verify/why3
why3 prove -P z3 c3l.mlw
# all of it, plus the negative control:
bash run_checks.sh
```

## Notes

`negative_control.mlw` holds two false goals; `run_checks.sh` fails if any prover proves one. Serialization is modelled as a digit string (length plus three digits); the constant suffix "/350" is not modelled, and neither is string parsing of arbitrary text (CBMC, Kani and Hypothesis cover real strings).

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
