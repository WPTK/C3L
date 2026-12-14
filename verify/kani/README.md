# C3L in Kani

A Rust crate (`src/lib.rs`) with the functions and `#[kani::proof]` harnesses. Inputs are `kani::any()` restricted with `kani::assume`. Kani also checks overflow and division by zero in every harness.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | Exhaustive for every u64 in 1..350 (`p1_one_band`). |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | Ground facts (`p2_boundaries`). |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | Exhaustive over 1..350 on byte buffers, `parse(serialize(w)) = Some(w)` (`p3_parse_serialize`); `p3b_parse_canonical` covers every byte string of length 0..7. |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | Bounded: every pair (`p4_mean_two`), and n up to 100,000 scores for every sum (`p4_mean_n`). |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | Bounded: every M up to 100,000 and S in 0..M (`p5_from_scale`). |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | Exhaustive over 1..350 (`p6_no_half`). |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | Exhaustive over 1..350 (`p7_clamp`). |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | Exhaustive over 1..350 (`p8_round_trip`); the count is a loop over all 350 scores asserting 32 (`p8b_count_32`, unwind 352). |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

`cargo install --locked kani-verifier --version 0.68.0` then `cargo kani setup` (Linux or macOS).

## Run

```
cd verify/kani
cargo kani
# or, with a check on the summary line:
bash run_checks.sh
```

## Notes

`neg_false_claim` is marked `#[kani::should_panic]`: it asserts the false naive round trip claim, and passes only because Kani finds the failure. Twelve harnesses in all.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
