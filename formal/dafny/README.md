# C3L in Dafny

`C3L.dfy` defines C3L as functions over `int` and proves each fact as a lemma
with `ensures` contracts. There is no `assume` and no `{:axiom}`. Round half up
of a / b is `(2a + b) / (2b)` (Dafny integer division; every divisor is positive).

## Run

Needs [Dafny](https://github.com/dafny-lang/dafny/releases) 4.x (the release zip
bundles .NET and Z3).

```
dafny verify formal/dafny/C3L.dfy
```

Expected: `Dafny program verifier finished with 46 verified, 0 errors`. Checked
with Dafny 4.11.0 on Windows.

## Proved for all inputs

* `RoundedMeanBounds(s, n)`: for every `n >= 1` and `n <= s <= 350 n`, the rounded
  mean `s / n` is 1..350.
* `AggregateValid(xs)`: the rounded mean of any non-empty sequence of valid scores
  is a valid score (by induction through `SumBounds`).
* `FromScaleValid(s, m)`: `from_scale` is valid for every `m > 0` and `0 <= s <= m`.
* `ParseSerialize(w)`: parsing the digits of a serialized score gives the score
  back (digits model: 1 to 3 digits, no leading zero, value 1..350).

## Proved over the scores 1..350 (quantified statements, discharged by Z3)

* `EveryScoreInExactlyOneBand`: each score is in exactly one band, and `Band` names it.
* `BandBoundaries`: 70/71, 140/141, 210/211, 280/281, plus 1 and 350.
* `ZeroAnd351AreNotValid`: 0 and 351 are not valid and are in no band.
* `Aggregate2Valid`: the rounded mean of two valid scores is valid.
* `NoExactHalves`: none of the four rounded display variants lands on a half.
* `ClampChangesExactly1To8`: the quarter-star clamp changes the result exactly for 1..8.
* `QuarterUnitsInRange`: quarter units are 1..20.
* `NaiveRoundTripFails`: 71 returns 70, which is one band lower.
* `RoundTripValid`: the round trip returns a valid score.
* `BandChangesExactlyOn32Scores`: the band changes exactly for 71-78, 141-148,
  211-218, 281-288.
* `ChangeIsToTheBandBelow`: a change is always to the band directly below.
* `BandWithinOne`: the band never moves by more than one.
* `RoundTripKeepsQuarterUnits`: the quarter units are kept.
* `RoundTripDistance`: the score moves by at most 17 points, and by at most 9 from score 9.
* `BandChangeCountIs32`: exactly 32 scores change band (by induction, with a closed form).
