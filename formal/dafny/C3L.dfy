// C3L, the 350-point rating scale, in Dafny. Author: WPTK. License: MIT.
//
// Round half up of a / b is (2a + b) div (2b). All arithmetic is over int.
// Every lemma is proved by the Dafny verifier (no `assume`, no `{:axiom}`).
// The facts about 1..350 are proved as quantified statements that Z3
// discharges. The rounded mean (any length) and from_scale (any M > 0) are
// proved for unbounded inputs.

module C3L {

  // ---------- definitions ----------

  /** Round half up of a / b. */
  function RoundDiv(a: int, b: int): int
    requires b > 0
  {
    (2 * a + b) / (2 * b)
  }

  /** A valid score is an integer from 1 to 350. */
  predicate Valid(w: int) {
    1 <= w <= 350
  }

  /** Band number 1 (Poor) to 5 (Excellent): ceil(w / 70). */
  function Band(w: int): int {
    (w + 69) / 70
  }

  /** Band b holds the scores (b - 1) * 70 + 1 up to b * 70. */
  predicate InBand(w: int, b: int) {
    1 <= b <= 5 && (b - 1) * 70 < w && w <= b * 70
  }

  function B(w: int, b: int): int {
    if InBand(w, b) then 1 else 0
  }

  /** How many of the five bands contain w. */
  function BandCount(w: int): int {
    B(w, 1) + B(w, 2) + B(w, 3) + B(w, 4) + B(w, 5)
  }

  function Abs(x: int): int {
    if x < 0 then -x else x
  }

  /** from_scale: round(350 S / M), at least 1. */
  function FromScale(s: int, m: int): int
    requires m > 0
  {
    var r := RoundDiv(350 * s, m);
    if r < 1 then 1 else r
  }

  /** Quarter-star units before the clamp: round(4w / 70). */
  function QRaw(w: int): int {
    RoundDiv(4 * w, 70)
  }

  /** Quarter units of a score, clamped to 1..20. */
  function QOf(w: int): int {
    var r := QRaw(w);
    if r < 1 then 1 else if r > 20 then 20 else r
  }

  /** From q quarter units back to a score: max(1, round(350 q / 20)). */
  function Back(q: int): int {
    var r := RoundDiv(350 * q, 20);
    if r < 1 then 1 else r
  }

  /** The round trip: score, quarter stars, score. */
  function Rt(w: int): int {
    Back(QOf(w))
  }

  /** a / b is exactly a whole number plus one half, for integer a and b > 0. */
  predicate IsHalf(a: int, b: int)
    requires b > 0
  {
    (2 * a) % (2 * b) == b
  }

  // ---------- serialization, over the digits of the numerator ----------

  datatype Option<T> = None | Some(value: T)

  /** The decimal digits of a valid score, most significant first. The constant
      suffix "/350" is the same for every score and is not modelled. */
  function Serialize(w: int): seq<int>
    requires Valid(w)
  {
    if w < 10 then [w]
    else if w < 100 then [w / 10, w % 10]
    else [w / 100, (w / 10) % 10, w % 10]
  }

  /** Value of the digits read left to right, starting from acc. */
  function Fold(ds: seq<int>, acc: int): int
    decreases |ds|
  {
    if |ds| == 0 then acc else Fold(ds[1..], acc * 10 + ds[0])
  }

  predicate AllDigits(ds: seq<int>) {
    forall i :: 0 <= i < |ds| ==> 0 <= ds[i] <= 9
  }

  /** Parse digits: 1 to 3 ASCII digits, no leading zero, value 1..350. */
  function Parse(ds: seq<int>): Option<int> {
    if 1 <= |ds| <= 3 && AllDigits(ds) && ds[0] != 0 && Valid(Fold(ds, 0))
    then Some(Fold(ds, 0))
    else None
  }

  // ---------- bands ----------

  /** Every valid score is in exactly one band, and Band names that band. */
  lemma EveryScoreInExactlyOneBand()
    ensures forall w :: Valid(w) ==> BandCount(w) == 1 && InBand(w, Band(w))
  {
  }

  /** The boundaries are 70/71, 140/141, 210/211 and 280/281. */
  lemma BandBoundaries()
    ensures Band(1) == 1 && Band(70) == 1 && Band(71) == 2 && Band(140) == 2
    ensures Band(141) == 3 && Band(210) == 3 && Band(211) == 4 && Band(280) == 4
    ensures Band(281) == 5 && Band(350) == 5
  {
  }

  /** 0 and 351 are not valid scores and are in no band. */
  lemma ZeroAnd351AreNotValid()
    ensures !Valid(0) && !Valid(351) && BandCount(0) == 0 && BandCount(351) == 0
  {
  }

  // ---------- serialization ----------

  /** Parsing the serialized form of any valid score gives the score back. */
  lemma ParseSerialize(w: int)
    requires Valid(w)
    ensures Parse(Serialize(w)) == Some(w)
  {
    var ds := Serialize(w);
    if w < 10 {
      assert ds == [w];
      assert Fold(ds, 0) == w;
    } else if w < 100 {
      assert ds == [w / 10, w % 10];
      assert ds[1..] == [w % 10];
      assert Fold(ds, 0) == Fold([w % 10], w / 10);
      assert Fold([w % 10], w / 10) == Fold([], (w / 10) * 10 + w % 10);
      assert Fold(ds, 0) == w;
    } else {
      assert ds == [w / 100, (w / 10) % 10, w % 10];
      assert ds[1..] == [(w / 10) % 10, w % 10];
      assert ds[1..][1..] == [w % 10];
      assert Fold(ds, 0) == Fold(ds[1..], w / 100);
      assert Fold(ds[1..], w / 100) == Fold([w % 10], w / 100 * 10 + (w / 10) % 10);
      assert Fold([w % 10], w / 100 * 10 + (w / 10) % 10) == Fold([], (w / 100 * 10 + (w / 10) % 10) * 10 + w % 10);
      assert Fold(ds, 0) == w;
    }
  }

  // ---------- aggregate ----------

  /** Rounded mean of s over n, for every n >= 1 and n <= s <= 350 n, is 1..350. */
  lemma RoundedMeanBounds(s: int, n: int)
    requires n >= 1 && n <= s && s <= 350 * n
    ensures 1 <= RoundDiv(s, n) <= 350
  {
    var r := RoundDiv(s, n);
    assert 2 * n * r <= 2 * s + n < 2 * n * (r + 1) by { DivBounds(2 * s + n, 2 * n); }
    if r < 1 {
      assert r <= 0;
      assert 2 * n * r <= 0 by { MulNonPos(2 * n, r); }
      assert false;
    }
    if r > 350 {
      assert 2 * n * r >= 2 * n * 351 by { MulMono(2 * n, 351, r); }
      assert false;
    }
  }

  lemma DivBounds(x: int, y: int)
    requires y > 0
    ensures y * (x / y) <= x < y * (x / y) + y
  {
  }

  lemma MulNonPos(a: int, r: int)
    requires a >= 0 && r <= 0
    ensures a * r <= 0
  {
    assert a * r == -(a * (-r));
    MulNonNeg(a, -r);
  }

  lemma MulNonNeg(a: int, c: int)
    requires a >= 0 && c >= 0
    ensures a * c >= 0
    decreases c
  {
    if c > 0 { MulNonNeg(a, c - 1); }
  }

  lemma MulMono(a: int, b: int, c: int)
    requires a >= 0 && b <= c
    ensures a * b <= a * c
  {
    assert a * c - a * b == a * (c - b);
    MulNonNeg(a, c - b);
  }

  function Sum(xs: seq<int>): int
    decreases |xs|
  {
    if |xs| == 0 then 0 else xs[0] + Sum(xs[1..])
  }

  /** Aggregate of a list: the mean rounded half up. */
  function Aggregate(xs: seq<int>): int
    requires |xs| >= 1
  {
    RoundDiv(Sum(xs), |xs|)
  }

  lemma SumBounds(xs: seq<int>)
    requires forall i :: 0 <= i < |xs| ==> Valid(xs[i])
    ensures |xs| <= Sum(xs) <= 350 * |xs|
    decreases |xs|
  {
    if |xs| > 0 {
      SumBounds(xs[1..]);
    }
  }

  /** The rounded mean of a non-empty list of valid scores is a valid score. */
  lemma AggregateValid(xs: seq<int>)
    requires |xs| >= 1
    requires forall i :: 0 <= i < |xs| ==> Valid(xs[i])
    ensures Valid(Aggregate(xs))
  {
    SumBounds(xs);
    RoundedMeanBounds(Sum(xs), |xs|);
  }

  /** The aggregate of two valid scores is a valid score. */
  lemma Aggregate2Valid()
    ensures forall a, b :: Valid(a) && Valid(b) ==> Valid(RoundDiv(a + b, 2))
  {
  }

  // ---------- conversion from another scale ----------

  /** from_scale gives a valid score for every M > 0 and every S from 0 to M. */
  lemma FromScaleValid(s: int, m: int)
    requires m > 0 && 0 <= s <= m
    ensures Valid(FromScale(s, m))
  {
    var r := RoundDiv(350 * s, m);
    assert 2 * m * r <= 2 * (350 * s) + m < 2 * m * (r + 1) by { DivBounds(2 * (350 * s) + m, 2 * m); }
    assert 350 * s <= 350 * m by { MulMono(350, s, m); }
    if r > 350 {
      assert 2 * m * r >= 2 * m * 351 by { MulMono(2 * m, 351, r); }
      assert false;
    }
  }

  // ---------- rounded variants never land on a half ----------

  /** For scores 1..350, none of quarter-star (4w/70), half-star (2w/70),
      one-decimal 10-point (10w/35) or integer 100-point (2w/7) is exactly on a half. */
  lemma NoExactHalves()
    ensures forall w :: Valid(w) ==>
      !IsHalf(4 * w, 70) && !IsHalf(2 * w, 70) && !IsHalf(10 * w, 35) && !IsHalf(2 * w, 7)
  {
  }

  // ---------- quarter stars ----------

  /** The clamp changes the quarter-star result exactly for the scores 1..8. */
  lemma ClampChangesExactly1To8()
    ensures forall w :: Valid(w) ==> (QOf(w) != QRaw(w) <==> w <= 8)
  {
  }

  /** Quarter units of a valid score are 1..20. */
  lemma QuarterUnitsInRange()
    ensures forall w :: Valid(w) ==> 1 <= QOf(w) <= 20
  {
  }

  // ---------- the quarter-star round trip ----------

  /** The naive claim is false: 71 is Fair, its round trip is 70, which is Poor. */
  lemma NaiveRoundTripFails()
    ensures Rt(71) == 70 && Band(71) == 2 && Band(Rt(71)) == 1
  {
  }

  lemma RoundTripValid()
    ensures forall w :: Valid(w) ==> Valid(Rt(w))
  {
  }

  /** The band changes exactly for 71..78, 141..148, 211..218 and 281..288. */
  predicate Changed(w: int) {
    (71 <= w <= 78) || (141 <= w <= 148) || (211 <= w <= 218) || (281 <= w <= 288)
  }

  lemma BandChangesExactlyOn32Scores()
    ensures forall w :: Valid(w) ==> (Band(Rt(w)) != Band(w) <==> Changed(w))
  {
  }

  /** When the band changes it moves to the band directly below. */
  lemma ChangeIsToTheBandBelow()
    ensures forall w :: Valid(w) && Band(Rt(w)) != Band(w) ==> Band(Rt(w)) == Band(w) - 1
  {
  }

  /** The band never moves by more than one. */
  lemma BandWithinOne()
    ensures forall w :: Valid(w) ==> Abs(Band(Rt(w)) - Band(w)) <= 1
  {
  }

  /** The round trip keeps the quarter units. */
  lemma RoundTripKeepsQuarterUnits()
    ensures forall w :: Valid(w) ==> QOf(Rt(w)) == QOf(w)
  {
  }

  /** The round trip moves a score by at most 17 points, and by at most 9 from score 9. */
  lemma RoundTripDistance()
    ensures forall w :: Valid(w) ==> Abs(Rt(w) - w) <= 17
    ensures forall w :: 9 <= w <= 350 ==> Abs(Rt(w) - w) <= 9
  {
  }

  /** The number of changed scores among 1..n. */
  function CountChanged(n: int): int
    decreases n
  {
    if n <= 0 then 0 else CountChanged(n - 1) + (if Band(Rt(n)) != Band(n) then 1 else 0)
  }

  function Clip(x: int): int {
    if x < 0 then 0 else if x > 8 then 8 else x
  }

  lemma CountClosedForm(n: int)
    requires 0 <= n <= 350
    ensures CountChanged(n) == Clip(n - 70) + Clip(n - 140) + Clip(n - 210) + Clip(n - 280)
    decreases n
  {
    if n > 0 {
      CountClosedForm(n - 1);
      BandChangesExactlyOn32Scores();
    }
  }

  /** Exactly 32 scores change band. */
  lemma BandChangeCountIs32()
    ensures CountChanged(350) == 32
  {
    CountClosedForm(350);
  }
}
