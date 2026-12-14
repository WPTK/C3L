# C3L in TLA+

`C3L.tla` defines C3L as operators over integers and states each fact as an
`ASSUME` (checked by TLC when it starts). The per-score facts are also in the
state invariant `Inv` over a variable `w` that ranges over 1..350, so TLC checks
them state by state. `C3L.cfg` selects `Spec` and `INVARIANT Inv`.

TLC works by enumeration. Every fact here is **checked over a finite range**, not
proved for all inputs. Round half up of a / b is `(2a + b) \div (2b)`.

## Run

Needs Java and [`tla2tools.jar`](https://github.com/tlaplus/tlaplus/releases) (TLC).

```
cd formal/tla
java -cp tla2tools.jar tlc2.TLC -config C3L.cfg -metadir /tmp/tlc C3L.tla
```

Expected last lines: `Model checking completed. No error has been found.` and
`350 distinct states found`. Checked with TLC 2.19 (tla2tools v1.7.4) on Java 17.

## Properties

* `EveryScoreInExactlyOneBand`: every score 1..350 is in exactly one band, and
  `Band(w) = ceil(w / 70)` names that band.
* `BandBoundaries`: the boundaries are 70/71, 140/141, 210/211, 280/281 (and 1, 350).
* `OutsideScale`: 0 and 351 are not valid scores and are in no band.
* `ParseSerialize`: parsing the digits of a serialized score gives the score back
  (digits model: 1 to 3 digits, no leading zero, value 1..350).
* `Aggregate2Valid`: the rounded mean of any two valid scores is valid (all 122,500 pairs).
* `MeanValidForCounts`: for each count n from 1 to 12 and every sum s from n to
  350 n, the rounded mean s / n is 1..350 (covers every list of up to 12 scores).
* `FromScaleValid`: `from_scale` is valid for every maximum 1..100 and value 0..M.
* `NoExactHalves`: for scores 1..350, none of the quarter-star, half-star,
  one-decimal 10-point or integer 100-point values lands exactly on a half.
* `ClampChangesExactly1To8`: the quarter-star clamp changes the result exactly for 1..8.
* `QuarterUnitsInRange`: quarter units are 1..20.
* `NaiveRoundTripFails`: 71 returns 70, which is in the band below.
* `RoundTripValid`: the round trip returns a valid score.
* `BandChangesExactlyOn32Scores`: the band changes exactly for 71-78, 141-148,
  211-218 and 281-288.
* `BandChangeCount`: there are exactly 32 such scores.
* `ChangeIsToTheBandBelow`: when the band changes it moves to the band directly below.
* `BandWithinOne`: the band never moves by more than one.
* `RoundTripKeepsQuarterUnits`: converting the returned score gives the same quarter units.
