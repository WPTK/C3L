/*
 * C3L, the 350-point rating scale: scores, bands and the quarter-star
 * conversion, modelled with integer arithmetic.
 *
 * Author: WPTK. License: MIT.
 *
 * Alloy integers are bounded by bit width. Every command uses "for 10 Int",
 * whose range is -512 to 511. The formulas are restructured so that every
 * intermediate value stays small; the largest is band's w + 69 = 419.
 *
 * The specification's formulas, and the equivalent small forms used here
 * (tests/test_formal_claims.py checks the equivalence for every score):
 *   quarter units  q = round_half_up(4W / 70) = round_half_up(2W / 35)
 *                    = 2 * (W div 35) + t, where r = W rem 35 and
 *                      t = 0 if r < 9, 1 if 9 <= r < 27, 2 if r >= 27
 *   back to a score  W' = max(1, round_half_up(350 q / 20)) = 17 q + (q + 1) div 2
 *                    for q >= 1
 */
open util/integer

// The valid scores: integers 1 to 350. 0 is not valid.
fun Score : set Int { { w: Int | w >= 1 and w =< 350 } }

// The band numbers 1 (Poor) to 5 (Excellent).
fun Bands : set Int { Int[1] + Int[2] + Int[3] + Int[4] + Int[5] }

// Band b holds the scores (b-1)*70 + 1 up to b*70.
pred inBand [w: Int, b: Int] {
  b >= 1 and b =< 5
  w > mul[sub[b, 1], 70]
  w =< mul[b, 70]
}

// Band number by formula: ceil(W / 70).
fun band [w: Int] : Int { div[add[w, 69], 70] }

// Quarter-star units before the clamp: round(4W / 70), in small form.
fun qRaw [w: Int] : Int {
  add[mul[2, div[w, 35]],
      (rem[w, 35] >= 27 => 2 else (rem[w, 35] >= 9 => 1 else 0))]
}

// Clamp to 1..20 quarter units (0.25 to 5.00 stars).
fun clampQ [r: Int] : Int { r < 1 => 1 else (r > 20 => 20 else r) }

// Quarter-star units of a score.
fun qOf [w: Int] : Int { clampQ[qRaw[w]] }

// Back from q quarter units (q >= 1) to a score on the 350 scale:
// round(350 q / 20), in small form. It is at least 17 + 1, so the floor of 1 never applies.
fun back [q: Int] : Int { add[mul[17, q], div[add[q, 1], 2]] }

// The full round trip: score, quarter stars, score.
fun rt [w: Int] : Int { back[qOf[w]] }

// Absolute difference.
fun dist [a: Int, b: Int] : Int { a > b => sub[a, b] else sub[b, a] }

// The 32 scores whose band changes: 71 to 78, 141 to 148, 211 to 218, 281 to 288.
pred inChangeSet [w: Int] {
  w > 70
  rem[sub[w, 1], 70] =< 7
}

// ---- Bands ----

// Every score is in exactly one band.
check EveryScoreInExactlyOneBand {
  all w: Score | one b: Bands | inBand[w, b]
} for 10 Int expect 0

// The band formula names that one band.
check BandFormulaIsTheBand {
  all w: Score | inBand[w, band[w]]
} for 10 Int expect 0

// The boundaries are 70/71, 140/141, 210/211, 280/281.
check Boundaries {
  band[1] = 1 and band[70] = 1 and band[71] = 2
  and band[140] = 2 and band[141] = 3
  and band[210] = 3 and band[211] = 4
  and band[280] = 4 and band[281] = 5 and band[350] = 5
} for 10 Int expect 0

// ---- Quarter stars ----

// The clamp changes the result exactly for the scores 1 to 8.
check ClampChangesExactlyScores1To8 {
  all w: Score | (qOf[w] != qRaw[w]) <=> (w =< 8)
} for 10 Int expect 0

// Quarter units are always 1 to 20.
check QuarterUnitsInRange {
  all w: Score | qOf[w] >= 1 and qOf[w] =< 20
} for 10 Int expect 0

// ---- Round trip ----

// The round trip always returns a valid score.
check RoundTripIsValidScore {
  all w: Score | rt[w] in Score
} for 10 Int expect 0

// The naive claim, that the round trip keeps the band, is false.
// This run finds a score whose band changes (71 is one).
run NaiveRoundTripBandCounterexample {
  some w: Score | band[rt[w]] != band[w]
} for 10 Int expect 1

// Exactly the 32 scores in the change set change band; no others do.
check BandChangesExactlyOnChangeSet {
  all w: Score | (band[rt[w]] != band[w]) <=> inChangeSet[w]
} for 10 Int expect 0

// The true weaker property: the band moves by at most one.
check RoundTripBandWithinOne {
  all w: Score | dist[band[rt[w]], band[w]] =< 1
} for 10 Int expect 0

// The round trip moves a score by at most 17 points (the largest case is 1, which returns 18).
check RoundTripDistanceAtMost17 {
  all w: Score | dist[rt[w], w] =< 17
} for 10 Int expect 0

// Outside the clamp (scores 9 and up) it moves a score by at most 9 points.
check RoundTripDistanceAtMost9AboveClamp {
  all w: Score | w >= 9 implies dist[rt[w], w] =< 9
} for 10 Int expect 0

// Converting again gives the same quarter units: the round trip is stable.
check RoundTripKeepsQuarterUnits {
  all w: Score | qOf[rt[w]] = qOf[w]
} for 10 Int expect 0
