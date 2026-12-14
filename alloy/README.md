# C3L in Alloy 6

`c3l.als` models the C3L scale with Alloy integers: valid scores (1 to 350), the five
bands of 70, the quarter-star conversion and the round trip back to a score. Every
command uses `for 10 Int` (range -512 to 511). The arithmetic is restructured so every
intermediate value stays small (largest 419); the small forms are equal to the
specified round-half-up formulas for every score, which `tests/test_formal_claims.py`
checks.

Quarter-star round trip, true result (checked by brute force, by Alloy and by Lean):
score to quarter stars to score does **not** always keep the band. Exactly 32 scores
change band, 71 to 78, 141 to 148, 211 to 218 and 281 to 288, each into the band below
(71 returns 70). The band never moves by more than one, and the score moves by at most
17 points (score 1 returns 18); from score 9 up, by at most 9.

## Commands

For each `check`, no counterexample is expected (Alloy reports `UNSAT`). For each `run`,
an instance is expected (`SAT`).

| Command | What it checks | Expected |
| --- | --- | --- |
| `check EveryScoreInExactlyOneBand` | every score 1 to 350 is in exactly one of bands 1 to 5 | no counterexample |
| `check BandFormulaIsTheBand` | ceil(W / 70) names the band the score is in | no counterexample |
| `check Boundaries` | bands change at 70/71, 140/141, 210/211, 280/281 | no counterexample |
| `check ClampChangesExactlyScores1To8` | the quarter-star clamp changes the value exactly for scores 1 to 8 | no counterexample |
| `check QuarterUnitsInRange` | quarter units are 1 to 20 | no counterexample |
| `check RoundTripIsValidScore` | the round trip returns a score from 1 to 350 | no counterexample |
| `run NaiveRoundTripBandCounterexample` | some score changes band in the round trip | instance expected |
| `check BandChangesExactlyOnChangeSet` | the band changes exactly for 71 to 78, 141 to 148, 211 to 218, 281 to 288 | no counterexample |
| `check RoundTripBandWithinOne` | the band moves by at most one | no counterexample |
| `check RoundTripDistanceAtMost17` | the score moves by at most 17 points | no counterexample |
| `check RoundTripDistanceAtMost9AboveClamp` | from score 9 up, it moves by at most 9 points | no counterexample |
| `check RoundTripKeepsQuarterUnits` | converting the returned score gives the same quarter units | no counterexample |

## Running

Needs Java and the Alloy 6.2.0 jar (`org.alloytools.alloy.dist.jar`, from the
[AlloyTools releases](https://github.com/AlloyTools/org.alloytools.alloy/releases)).
`scripts/build_formal.sh` runs this and the Lean build.

```
java -jar org.alloytools.alloy.dist.jar exec -f -t text -o <output-dir> alloy/c3l.als
```

Alloy 6.2.0 prints the results on standard error. Real output (about 90 seconds on
Windows, Java 17):

```
00. check EveryScoreInExactlyOneBand     0       UNSAT
01. check BandFormulaIsTheBand     0       UNSAT
02. check Boundaries               0       UNSAT
03. check ClampChangesExactlyScores1To8     0       UNSAT
04. check QuarterUnitsInRange      0       UNSAT
05. check RoundTripIsValidScore     0       UNSAT
06. run   NaiveRoundTripBandCounterexample     0    1/1     SAT
07. check BandChangesExactlyOnChangeSet     0       UNSAT
08. check RoundTripBandWithinOne     0       UNSAT
09. check RoundTripDistanceAtMost17     0       UNSAT
10. check RoundTripDistanceAtMost9AboveClamp     0       UNSAT
11. check RoundTripKeepsQuarterUnits     0       UNSAT
```

A `check` that finds a counterexample prints `SAT`; a `run` with no instance prints
`UNSAT`. One command: add `-c <name>`.
