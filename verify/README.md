# More verification of C3L

Eight tools state and check the same facts about the C3L scale, in addition to `alloy/` and `lean/`. Each folder has a README that lists every property in plain words, says whether the tool gives a general proof or an exhaustive or bounded check, and gives the exact command.

| Tool | Folder | Style |
| --- | --- | --- |
| Why3 | `why3/` | SMT proofs, general |
| Agda | `agda/` | computation by the type checker, finite |
| CBMC | `cbmc/` | bit-precise model checking, bounded |
| Kani | `kani/` | Rust model checking, bounded |
| Clingo | `clingo/` | answer set programming, finite |
| MiniZinc | `minizinc/` | constraint search, finite |
| SPARK | `spark/` | contracts, proof with GNATprove and executable assertions |
| Hypothesis | `hypothesis/` | property tests and exhaustive enumeration |

The facts, numbered the same way in every folder:

* P1: Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it.
* P2: The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores.
* P3: parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores.
* P4: The rounded mean of valid scores is a valid score (two scores, and n scores).
* P5: from_scale always yields a valid score, for 0 <= S <= M, M > 0.
* P6: No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7).
* P7: The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20.
* P8: The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70).

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

Run them all (each tool must be installed, see the folder READMEs and `.github/workflows/verify-more.yml`):

```
bash scripts/check_verify_more.sh
bash scripts/check_verify_more.sh cbmc kani   # selected tools
```

`tests/test_verify_more.py` (pytest, standard library only) brute-forces every fact with the reference implementation and fails if an escape hatch (`sorry`, `admit`, `postulate`, `assume false`, a TERMINATING pragma, `pragma Assume`, `__CPROVER_assume(0)`) appears in a source file here.
