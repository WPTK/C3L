/-
C3L, the 350-point rating scale, over Nat with explicit integer formulas.
Author: WPTK. License: MIT.

Round half up of a / b is (2 * a + b) / (2 * b), natural-number division.

Theorems proved by `native_decide` check a Bool-valued function over every
case. `native_decide` trusts the Lean compiler and evaluator in addition to
the kernel. Theorems proved by `decide`, `omega` or plain induction do not.
-/

namespace C3L

/-- Round half up of a / b. -/
def roundDiv (a b : Nat) : Nat := (2 * a + b) / (2 * b)

/-- A valid score is an integer from 1 to 350. -/
def valid (w : Nat) : Bool := decide (1 ≤ w) && decide (w ≤ 350)

/-- Band number 1 (Poor) to 5 (Excellent): ceil(w / 70). -/
def band (w : Nat) : Nat := (w + 69) / 70

/-- Band b holds the scores (b - 1) * 70 + 1 up to b * 70. -/
def inBand (w b : Nat) : Bool :=
  decide (1 ≤ b) && decide (b ≤ 5) && decide ((b - 1) * 70 < w) && decide (w ≤ b * 70)

/-- Absolute difference. -/
def dist (a b : Nat) : Nat := if a ≤ b then b - a else a - b

/-- Serialized form of a score. -/
def serialize (w : Nat) : String := toString w ++ "/350"

/-- Parse a serialized score: ASCII digits, no leading zero, at most three
digits, denominator exactly 350, value 1 to 350. -/
def parse (s : String) : Option Nat :=
  match s.splitOn "/" with
  | [n, d] =>
    if d == "350" && decide (n.length ≤ 3) && n.all Char.isDigit && n.front != '0' then
      match n.toNat? with
      | some v => if valid v then some v else none
      | none => none
    else none
  | _ => none

/-- Aggregate of two scores. -/
def aggregate2 (a b : Nat) : Nat := roundDiv (a + b) 2

/-- Sum of a list. -/
def sumList : List Nat → Nat
  | [] => 0
  | x :: t => x + sumList t

/-- Aggregate of a list: the mean rounded half up. -/
def aggregate (xs : List Nat) : Nat := roundDiv (sumList xs) xs.length

/-- Convert value s on a scale with maximum m: round(350 * s / m), at least 1. -/
def fromScale (s m : Nat) : Nat := max 1 (roundDiv (350 * s) m)

/-- True when a / b is exactly a whole number plus one half. -/
def isHalf (a b : Nat) : Bool := (2 * a) % (2 * b) == b

/-- Quarter-star units before the clamp: round(4w / 70). -/
def qRaw (w : Nat) : Nat := roundDiv (4 * w) 70

/-- Clamp to 1 through 20 quarter units (0.25 through 5.00 stars). -/
def clampQ (q : Nat) : Nat := min 20 (max 1 q)

/-- Quarter units of a score. -/
def qOf (w : Nat) : Nat := clampQ (qRaw w)

/-- From q quarter units back to a score: max 1 (round(350 q / 20)). -/
def back (q : Nat) : Nat := max 1 (roundDiv (350 * q) 20)

/-- The round trip: score, quarter stars, score. -/
def rt (w : Nat) : Nat := back (qOf w)

/-! ### Bands -/

/-- 0 and 351 are not valid scores. -/
theorem zero_and_351_invalid : valid 0 = false ∧ valid 351 = false := by decide

/-- Every valid score is in exactly one band, and `band` names that band. -/
theorem every_score_in_exactly_one_band :
    (List.range 351).all (fun w =>
      !valid w ||
        (((List.range 6).filter (fun b => inBand w b)).length == 1 && inBand w (band w)))
      = true := by native_decide

/-- The band boundaries: 70/71, 140/141, 210/211, 280/281. -/
theorem band_boundaries :
    band 1 = 1 ∧ band 70 = 1 ∧ band 71 = 2 ∧ band 140 = 2 ∧ band 141 = 3 ∧
    band 210 = 3 ∧ band 211 = 4 ∧ band 280 = 4 ∧ band 281 = 5 ∧ band 350 = 5 := by decide

/-! ### Serialization -/

/-- parse after serialize gives back the score, for every valid score. -/
theorem parse_serialize :
    (List.range 351).all (fun w => !valid w || (parse (serialize w) == some w)) = true := by
  native_decide

/-! ### Aggregate -/

/-- The aggregate of any two valid scores is a valid score. -/
theorem aggregate2_valid :
    (List.range 351).all (fun a => (List.range 351).all (fun b =>
      !(valid a && valid b) || valid (aggregate2 a b))) = true := by
  native_decide

theorem sumList_ge (xs : List Nat) (h : ∀ x ∈ xs, 1 ≤ x) : xs.length ≤ sumList xs := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons x t ih =>
    have hx : 1 ≤ x := h x (by simp)
    have ht : t.length ≤ sumList t := ih (fun y hy => h y (by simp [hy]))
    show t.length + 1 ≤ x + sumList t
    omega

theorem sumList_le (xs : List Nat) (h : ∀ x ∈ xs, x ≤ 350) : sumList xs ≤ 350 * xs.length := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons x t ih =>
    have hx : x ≤ 350 := h x (by simp)
    have ht : sumList t ≤ 350 * t.length := ih (fun y hy => h y (by simp [hy]))
    show x + sumList t ≤ 350 * (t.length + 1)
    omega

/-- Rounded mean of s over n, with n ≤ s ≤ 350 n and n ≥ 1, is between 1 and 350. -/
theorem roundDiv_mean_bounds (s n : Nat) (hn : 1 ≤ n) (h1 : n ≤ s) (h2 : s ≤ 350 * n) :
    1 ≤ roundDiv s n ∧ roundDiv s n ≤ 350 := by
  unfold roundDiv
  have hd := Nat.div_add_mod (2 * s + n) (2 * n)
  have hm := Nat.mod_lt (2 * s + n) (show 2 * n > 0 by omega)
  generalize (2 * s + n) / (2 * n) = r at hd ⊢
  generalize (2 * s + n) % (2 * n) = m at hd hm
  constructor
  · rcases Nat.eq_zero_or_pos r with h | h
    · subst h
      omega
    · omega
  · rcases Nat.lt_or_ge 350 r with hc | hc
    · have hc' : 351 ≤ r := hc
      have hmul := Nat.mul_le_mul_left (2 * n) hc'
      omega
    · exact hc

theorem valid_of (w : Nat) (h1 : 1 ≤ w) (h2 : w ≤ 350) : valid w = true := by
  simp [valid, h1, h2]

/-- The rounded mean of a non-empty list of valid scores is a valid score. -/
theorem aggregate_valid (x : Nat) (t : List Nat)
    (h : ∀ y ∈ x :: t, 1 ≤ y ∧ y ≤ 350) : valid (aggregate (x :: t)) = true := by
  have hlo : ∀ y ∈ x :: t, 1 ≤ y := fun y hy => (h y hy).1
  have hhi : ∀ y ∈ x :: t, y ≤ 350 := fun y hy => (h y hy).2
  have h1 := sumList_ge (x :: t) hlo
  have h2 := sumList_le (x :: t) hhi
  have hlen : 1 ≤ (x :: t).length := by
    show 1 ≤ t.length + 1
    omega
  have hb := roundDiv_mean_bounds (sumList (x :: t)) (x :: t).length hlen h1 h2
  unfold aggregate
  exact valid_of _ hb.1 hb.2

/-! ### Conversion from another scale -/

/-- from_scale gives a valid score for every maximum 1 to 100 and value 0 to the maximum. -/
theorem fromScale_valid :
    (List.range 101).all (fun m => (List.range (m + 1)).all (fun s =>
      !decide (1 ≤ m) || valid (fromScale s m))) = true := by
  native_decide

/-! ### Rounded variants never land on a half -/

/-- For scores 1 to 350, none of quarter-star (4w/70), half-star (2w/70),
one-decimal 10-point (10w/35) or integer 100-point (w/3.5 = 2w/7) is exactly on a half. -/
theorem no_exact_halves :
    (List.range 351).all (fun w =>
      !valid w ||
        (!isHalf (4 * w) 70 && !isHalf (2 * w) 70 && !isHalf (10 * w) 35 && !isHalf (2 * w) 7))
      = true := by
  native_decide

/-! ### Quarter stars -/

/-- The clamp changes the quarter-star result exactly for the scores 1 to 8. -/
theorem clamp_changes_exactly_1_to_8 :
    (List.range 351).all (fun w =>
      !valid w || ((clampQ (qRaw w) != qRaw w) == decide (w ≤ 8))) = true := by
  native_decide

/-- Quarter units of a valid score are 1 to 20. -/
theorem quarter_units_in_range :
    (List.range 351).all (fun w =>
      !valid w || (decide (1 ≤ qOf w) && decide (qOf w ≤ 20))) = true := by
  native_decide

/-! ### Quarter-star round trip

The naive claim, that score to quarter stars to score keeps the band, is false.
Exactly 32 scores change band: 71 to 78, 141 to 148, 211 to 218 and 281 to 288.
Each falls into the band below. The true properties are proved after it. -/

/-- 71 returns 70, which is in a lower band. -/
theorem naive_round_trip_fails : rt 71 = 70 ∧ band 71 = 2 ∧ band (rt 71) = 1 := by decide

/-- The round trip returns a valid score. -/
theorem round_trip_valid :
    (List.range 351).all (fun w => !valid w || valid (rt w)) = true := by native_decide

/-- The band changes exactly for the 32 scores 71..78, 141..148, 211..218, 281..288. -/
theorem band_changes_exactly_on_32_scores :
    (List.range 351).all (fun w =>
      !valid w || ((band (rt w) != band w) == (decide (70 < w) && decide ((w - 1) % 70 ≤ 7))))
      = true := by
  native_decide

/-- There are exactly 32 such scores. -/
theorem band_change_count :
    ((List.range 351).filter (fun w => valid w && band (rt w) != band w)).length = 32 := by
  native_decide

/-- The band moves by at most one. -/
theorem round_trip_band_within_one :
    (List.range 351).all (fun w =>
      !valid w || decide (dist (band (rt w)) (band w) ≤ 1)) = true := by
  native_decide

/-- The round trip moves a score by at most 17 points. -/
theorem round_trip_distance_le_17 :
    (List.range 351).all (fun w => !valid w || decide (dist (rt w) w ≤ 17)) = true := by
  native_decide

/-- From score 9 up, the round trip moves a score by at most 9 points. -/
theorem round_trip_distance_le_9_from_9 :
    (List.range 351).all (fun w =>
      !valid w || decide (w < 9) || decide (dist (rt w) w ≤ 9)) = true := by
  native_decide

/-- The round trip keeps the quarter units: converting again gives the same value. -/
theorem round_trip_keeps_quarter_units :
    (List.range 351).all (fun w => !valid w || (qOf (rt w) == qOf w)) = true := by
  native_decide

end C3L
