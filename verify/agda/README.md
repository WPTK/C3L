# C3L in Agda

`C3L.agda` defines everything over `Nat` using only `Agda.Builtin` modules (no standard library is needed) with `--safe --without-K`. Each finite fact is a Bool predicate; the type checker computes it for the whole range, and `soundUpTo` (proved for every predicate and every bound) turns the computation into a statement for every w in range.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | Exhaustive by computation over 1..350 (p1), proved sound for the range. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | Ground facts by `refl` (p2-*). |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | Exhaustive over 1..350 (p3) and over every digit string of length 0..3 (p3b). |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | Exhaustive: every pair of scores (p4-pairs, 122,500 pairs) and n = 1..20 scores for every sum (p4-n). Not a general proof for every n. |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | Exhaustive for M = 1..100 and every S in 0..M (p5). Not a general proof for every M. |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | Exhaustive over 1..350 (p6). |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | Exhaustive over 1..350 (p7). |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | Exhaustive over 1..350 (p8); the count is `countChanged 350 = 32` by `refl` (p8-count). |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

`apt-get install agda-bin=2.8.0-2build1` (the Ubuntu release used by `ubuntu-latest` in CI). The file also needs to check with any Agda 2.6.3 or later.

## Run

```
cd verify/agda
agda --no-libraries C3L.agda
# or:
bash run_checks.sh
```

## Notes

The only general (unbounded) theorem is the soundness of the range checker. Every other fact is a finite check, which is what the facts are (they quantify over 1..350). `--safe` forbids postulates and unsafe pragmas.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
