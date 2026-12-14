# C3L in SPARK Ada

`src/c3l.ads` is a SPARK package with `subtype Score is Integer range 1 .. 350`, expression functions for the definitions, and ghost `Lemma_*` procedures with `Post` contracts and empty bodies. GNATprove proves the postconditions for every value of the parameter and the range checks of the functions. `src/check_all.adb` is compiled with `-gnata` and runs every contract and lemma postcondition as an executable assertion over all scores.

Definitions, over integers (W is a score; round half up of a/b is floor((2a + b) / (2b))):

* band number = ceil(W / 70) = (W + 69) div 70, for W in 1..350;
* quarter units q = clamp(round(4W / 70), 1, 20);
* back-conversion W' = max(1, round(350 q / 20)); the round trip is W to q to W';
* from_scale(S, M) = max(1, round(350 S / M)) for 0 <= S <= M, M > 0;
* serialization is "N/350", N written in decimal with no leading zero.

## Properties

| Property | In plain words | What this tool does |
| --- | --- | --- |
| P1 | Every score 1..350 is in exactly one band, and the band number ceil(W/70) names it. | General proof (GNATprove): `Lemma_One_Band` for every W. Also executed over 1..350. |
| P2 | The band boundaries are 70/71, 140/141, 210/211 and 280/281 (and 1 is in band 1, 350 in band 5). 0 and 351 are not scores. | General proof (GNATprove): `Lemma_Boundaries`. Also executed. |
| P3 | parse(serialize(W)) = W for every score. Extra: parse accepts only canonical strings, and only returns scores. | General proof (GNATprove): `Lemma_Parse_Serialize` for every W, `Lemma_Parse_Range` for every numeral. Also executed. |
| P4 | The rounded mean of valid scores is a valid score (two scores, and n scores). | General proof (GNATprove) through the range check of `Mean` for every n up to 1,000,000 and every sum in range; executed for every pair and n up to 20. |
| P5 | from_scale always yields a valid score, for 0 <= S <= M, M > 0. | General proof (GNATprove) through the range check of `From_Scale` for every M up to 1,000,000; executed for M up to 1000. |
| P6 | No rounded display variant lands exactly on a half for scores 1..350: half-star round(2W/70), quarter-star round(4W/70), 10-point round(10W/35), 100-point round(2W/7). | General proof (GNATprove): `Lemma_No_Half`. Also executed. |
| P7 | The quarter-star clamp changes the result exactly for scores 1..8; units are always 1..20 and the unclamped value never exceeds 20. | General proof (GNATprove): `Lemma_Clamp`. Also executed. |
| P8 | The quarter-star round trip returns a valid score; it changes the band for exactly 32 scores (71-78, 141-148, 211-218, 281-288), and always into the band below (71 returns 70). | General proof (GNATprove): `Lemma_Round_Trip` (band change exactly on the change set, always the band below). The count 32 is checked by execution only (`check_all`). |

General proof means the tool establishes the fact for all integers in the stated hypothesis. Exhaustive or bounded means it checks every value in a finite range (the range is named).

## Install

GNAT and gprbuild from apt (`apt-get install gnat gprbuild`) for the executable assertions; Alire 2.1.1 (`alr`) for GNATprove (`alr -n toolchain --select gnat_native gprbuild`, then the `gnatprove` crate listed in `alire.toml`).

## Run

```
cd verify/spark
gprbuild -P c3l_spark.gpr -p && ./obj/check_all     # executable assertions (GNAT, -gnata)
alr -n exec -- gnatprove -P c3l_spark.gpr       # proof (after `alr -n update`)
# both:
C3L_USE_ALIRE=1 bash run_checks.sh
```

## Notes

GNATprove 16.2.0 (installed through Alire in CI) proves all 56 checks: every range, overflow and division check, and every postcondition. Its provers are CVC5, Z3 and Alt-Ergo. If `gnatprove` is not installed, `run_checks.sh` runs only the executable assertions and says so; those are not a proof. The count 32 and the loops over all scores are executable checks only.

Part of the WPTK C3L verification work. MIT license (see the repository LICENSE).
