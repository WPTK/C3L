------------------------------- MODULE C3L -------------------------------
\* C3L, the 350-point rating scale, in TLA+. Author: WPTK. License: MIT.
\*
\* Round half up of a / b is (2a + b) \div (2b). Every fact is stated twice:
\* as an ASSUME (checked by TLC when it starts) and, for the per-score facts,
\* as the state invariant Inv over the variable w, which TLC checks for each
\* of the 350 scores. TLC checks by enumeration, so every fact here is checked
\* over a finite range, not proved for all inputs.

EXTENDS Integers, Sequences, FiniteSets

Scores == 1..350

RoundDiv(a, b) == (2 * a + b) \div (2 * b)

Valid(w) == w \in Scores

\* Band number 1 (Poor) to 5 (Excellent): ceil(w / 70).
Band(w) == (w + 69) \div 70

\* Band b holds the scores (b - 1) * 70 + 1 up to b * 70.
InBand(w, b) == b \in 1..5 /\ (b - 1) * 70 < w /\ w <= b * 70

Abs(x) == IF x < 0 THEN -x ELSE x

\* ---- serialization, over the digits of the numerator ----
\* The constant suffix "/350" is the same for every score and is not modelled.
Serialize(w) ==
    IF w < 10 THEN <<w>>
    ELSE IF w < 100 THEN <<w \div 10, w % 10>>
    ELSE <<w \div 100, (w \div 10) % 10, w % 10>>

\* Value of the digits read left to right.
RECURSIVE Fold(_, _)
Fold(ds, acc) == IF ds = <<>> THEN acc ELSE Fold(Tail(ds), acc * 10 + Head(ds))

AllDigits(ds) == \A i \in 1..Len(ds) : ds[i] \in 0..9

\* Parse: 1 to 3 digits, no leading zero, value 1..350. -1 means rejected.
Parse(ds) ==
    IF Len(ds) \in 1..3 /\ AllDigits(ds) /\ ds[1] # 0 /\ Valid(Fold(ds, 0))
    THEN Fold(ds, 0)
    ELSE -1

\* ---- aggregate ----
RECURSIVE Sum(_)
Sum(xs) == IF xs = <<>> THEN 0 ELSE Head(xs) + Sum(Tail(xs))
Aggregate(xs) == RoundDiv(Sum(xs), Len(xs))

\* ---- conversion from another scale ----
FromScale(s, m) == LET r == RoundDiv(350 * s, m) IN IF r < 1 THEN 1 ELSE r

\* ---- rounded variants ----
\* a / b is exactly a whole number plus one half.
IsHalf(a, b) == (2 * a) % (2 * b) = b

\* ---- quarter stars ----
QRaw(w) == RoundDiv(4 * w, 70)
QOf(w) == LET r == QRaw(w) IN IF r < 1 THEN 1 ELSE IF r > 20 THEN 20 ELSE r
Back(q) == LET r == RoundDiv(350 * q, 20) IN IF r < 1 THEN 1 ELSE r
Rt(w) == Back(QOf(w))

Changed == (71..78) \cup (141..148) \cup (211..218) \cup (281..288)

\* ======================= facts over all scores =======================

\* Every valid score is in exactly one band, and Band(w) names that band.
EveryScoreInExactlyOneBand ==
    \A w \in Scores :
        /\ Cardinality({b \in 1..5 : InBand(w, b)}) = 1
        /\ InBand(w, Band(w))

\* The boundaries are 70/71, 140/141, 210/211 and 280/281.
BandBoundaries ==
    /\ Band(1) = 1 /\ Band(70) = 1 /\ Band(71) = 2 /\ Band(140) = 2
    /\ Band(141) = 3 /\ Band(210) = 3 /\ Band(211) = 4 /\ Band(280) = 4
    /\ Band(281) = 5 /\ Band(350) = 5

\* 0 and 351 are not valid scores and are in no band.
OutsideScale ==
    /\ ~Valid(0) /\ ~Valid(351)
    /\ \A b \in 1..5 : ~InBand(0, b) /\ ~InBand(351, b)

\* parse after serialize gives the score back.
ParseSerialize == \A w \in Scores : Parse(Serialize(w)) = w

\* The rounded mean of two valid scores is a valid score.
Aggregate2Valid ==
    \A a, b \in Scores : Valid(RoundDiv(a + b, 2))

\* The rounded mean of n scores is valid, for each count n from 1 to 12 and
\* every possible sum s from n (all ones) to 350 n (all 350s). A list of n valid
\* scores has a sum in this range, so this covers every list of up to 12 scores.
MeanValidForCounts ==
    \A n \in 1..12 : \A s \in n..(350 * n) : Valid(RoundDiv(s, n))

\* from_scale returns a valid score for every maximum 1 to 100 and every value 0..M.
FromScaleValid ==
    \A m \in 1..100 : \A s \in 0..m : Valid(FromScale(s, m))

\* None of quarter-star (4w/70), half-star (2w/70), one-decimal 10-point (10w/35)
\* or integer 100-point (2w/7) is exactly on a half.
NoExactHalves ==
    \A w \in Scores :
        /\ ~IsHalf(4 * w, 70)
        /\ ~IsHalf(2 * w, 70)
        /\ ~IsHalf(10 * w, 35)
        /\ ~IsHalf(2 * w, 7)

\* The quarter-star clamp changes the result exactly for the scores 1 to 8.
ClampChangesExactly1To8 ==
    \A w \in Scores : (QOf(w) # QRaw(w)) <=> (w <= 8)

\* Quarter units are 1 to 20.
QuarterUnitsInRange == \A w \in Scores : QOf(w) \in 1..20

\* The naive claim, that the round trip keeps the band, is false: 71 returns 70.
NaiveRoundTripFails == Rt(71) = 70 /\ Band(71) = 2 /\ Band(Rt(71)) = 1

\* The round trip returns a valid score.
RoundTripValid == \A w \in Scores : Valid(Rt(w))

\* The band changes exactly for 71..78, 141..148, 211..218 and 281..288.
BandChangesExactlyOn32Scores ==
    \A w \in Scores : (Band(Rt(w)) # Band(w)) <=> (w \in Changed)

\* There are exactly 32 such scores.
BandChangeCount ==
    /\ Cardinality(Changed) = 32
    /\ Cardinality({w \in Scores : Band(Rt(w)) # Band(w)}) = 32

\* Whenever the band changes, it moves to the band directly below.
ChangeIsToTheBandBelow ==
    \A w \in Scores : Band(Rt(w)) # Band(w) => Band(Rt(w)) = Band(w) - 1

\* The band never moves by more than one.
BandWithinOne == \A w \in Scores : Abs(Band(Rt(w)) - Band(w)) <= 1

\* The round trip keeps the quarter units.
RoundTripKeepsQuarterUnits == \A w \in Scores : QOf(Rt(w)) = QOf(w)

ASSUME EveryScoreInExactlyOneBand
ASSUME BandBoundaries
ASSUME OutsideScale
ASSUME ParseSerialize
ASSUME Aggregate2Valid
ASSUME MeanValidForCounts
ASSUME FromScaleValid
ASSUME NoExactHalves
ASSUME ClampChangesExactly1To8
ASSUME QuarterUnitsInRange
ASSUME NaiveRoundTripFails
ASSUME RoundTripValid
ASSUME BandChangesExactlyOn32Scores
ASSUME BandChangeCount
ASSUME ChangeIsToTheBandBelow
ASSUME BandWithinOne
ASSUME RoundTripKeepsQuarterUnits

\* ================= the same per-score facts as a state invariant =================

VARIABLE w

Init == w \in Scores
Next == UNCHANGED w
Spec == Init /\ [][Next]_w

Inv ==
    /\ w \in Scores
    /\ Cardinality({b \in 1..5 : InBand(w, b)}) = 1
    /\ InBand(w, Band(w))
    /\ Parse(Serialize(w)) = w
    /\ ~IsHalf(4 * w, 70) /\ ~IsHalf(2 * w, 70) /\ ~IsHalf(10 * w, 35) /\ ~IsHalf(2 * w, 7)
    /\ (QOf(w) # QRaw(w)) <=> (w <= 8)
    /\ QOf(w) \in 1..20
    /\ Valid(Rt(w))
    /\ (Band(Rt(w)) # Band(w)) <=> (w \in Changed)
    /\ Band(Rt(w)) # Band(w) => Band(Rt(w)) = Band(w) - 1
    /\ Abs(Band(Rt(w)) - Band(w)) <= 1
    /\ QOf(Rt(w)) = QOf(w)

=============================================================================
