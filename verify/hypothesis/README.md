# C3L with Hypothesis and exhaustive enumeration

`c3l_facts.py` is a plain-integer model of the definitions and one function per fact. `test_properties.py` runs property-based tests (Hypothesis) with random inputs far beyond the finite ranges; `test_exhaustive.py` enumerates all 350 scores, every pair of scores and every adjacent pair, and cross-checks the model against the reference implementation in `src/c3l`.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | Exhaustive over 1..350; sampled by Hypothesis. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | Exhaustive (ground facts). |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | Exhaustive over 1..350 on real strings; Hypothesis also feeds arbitrary text to `parse` and checks it accepts only canonical forms. |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | Exhaustive for every pair; Hypothesis samples lists of up to 200 scores. |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | Exhaustive for M up to 200; Hypothesis samples M up to 10^9. |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | Exhaustive over 1..350; sampled. |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | Exhaustive over 1..350; sampled. |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | Exhaustive over 1..350, including the exact change set, the band below and the count 32; sampled. |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

`pip install -r verify/hypothesis/requirements.txt` (Hypothesis 6.173.3, pytest). The main test suite does not collect this folder, so `python -m pytest` still works with only pytest installed.

## Run

```
python -m pytest verify/hypothesis -q
```

## Notes

Extra, checked only here: for every adjacent pair of scores the band number steps by 0 or 1 (by 1 exactly after 70, 140, 210, 280), the quarter units step by 0 or 1, and the round trip never decreases. Nothing here is a proof; it is the executable statement of the facts.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
