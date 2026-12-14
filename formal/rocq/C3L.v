(* C3L, the 350-point rating scale, in Rocq (Coq). Author: WPTK. License: MIT.

   Everything is over Z with explicit integer formulas. Round half up of a / b
   is (2a + b) / (2b), with Z.div (floor division; every divisor is positive).

   Facts about the scores 1 to 350 are proved with lia, or with vm_compute on a
   boolean checker over every score. The rounded mean (any list) and from_scale
   (any M > 0) are proved for all inputs. The file ends with Print Assumptions
   for every theorem: each must report "Closed under the global context". *)

Require Import ZArith.
Require Import Lia.
Require Import List.
Import ListNotations.
Open Scope Z_scope.

(* lia with division and modulo by constants made explicit (works in Coq 8.12 to Rocq 9). *)
Ltac zl := Z.to_euclidean_division_equations; lia.

(* ---------- definitions ---------- *)

(* Round half up of a / b. *)
Definition roundDiv (a b : Z) : Z := (2 * a + b) / (2 * b).

(* A valid score is an integer from 1 to 350. *)
Definition valid (w : Z) : Prop := 1 <= w <= 350.

(* Band number 1 (Poor) to 5 (Excellent): ceil(w / 70). *)
Definition band (w : Z) : Z := (w + 69) / 70.

(* Band b holds the scores (b - 1) * 70 + 1 up to b * 70. *)
Definition inBand (w b : Z) : Prop := 1 <= b <= 5 /\ (b - 1) * 70 < w <= b * 70.

(* from_scale: round(350 S / M), at least 1. *)
Definition fromScale (s m : Z) : Z := Z.max 1 (roundDiv (350 * s) m).

(* a / b is exactly a whole number plus one half. *)
Definition isHalf (a b : Z) : Prop := (2 * a) mod (2 * b) = b.

(* Quarter-star units before the clamp: round(4w / 70). *)
Definition qRaw (w : Z) : Z := roundDiv (4 * w) 70.

(* Quarter units, clamped to 1 through 20. *)
Definition qOf (w : Z) : Z := Z.min 20 (Z.max 1 (qRaw w)).

(* From q quarter units back to a score: max(1, round(350 q / 20)). *)
Definition back (q : Z) : Z := Z.max 1 (roundDiv (350 * q) 20).

(* The round trip: score, quarter stars, score. *)
Definition rt (w : Z) : Z := back (qOf w).

(* The 32 scores whose band changes. *)
Definition changed (w : Z) : Prop :=
  (71 <= w <= 78) \/ (141 <= w <= 148) \/ (211 <= w <= 218) \/ (281 <= w <= 288).

(* Serialization, over the digits of the numerator, most significant first.
   The constant suffix "/350" is the same for every score and is not modelled. *)
Definition serialize (w : Z) : list Z :=
  if w <? 10 then [w]
  else if w <? 100 then [w / 10; w mod 10]
  else [w / 100; (w / 10) mod 10; w mod 10].

Definition fold (ds : list Z) (acc : Z) : Z :=
  fold_left (fun a d => a * 10 + d) ds acc.

Definition allDigits (ds : list Z) : bool :=
  forallb (fun d => andb (0 <=? d) (d <=? 9)) ds.

(* Parse: 1 to 3 digits, no leading zero, value 1..350. *)
Definition parse (ds : list Z) : option Z :=
  match ds with
  | [] => None
  | d0 :: _ =>
    if andb (andb (andb (andb (Nat.leb (length ds) 3) (allDigits ds)) (negb (d0 =? 0)))
            (1 <=? fold ds 0)) (fold ds 0 <=? 350)
    then Some (fold ds 0) else None
  end.

(* Sum and aggregate of a list: the mean rounded half up. *)
Definition sumZ (xs : list Z) : Z := fold_right Z.add 0 xs.
Definition aggregate (xs : list Z) : Z := roundDiv (sumZ xs) (Z.of_nat (length xs)).

(* ---------- checking every score by computation ---------- *)

Definition range : list Z := map Z.of_nat (seq 1 350).

Lemma in_range : forall w, In w range <-> 1 <= w <= 350.
Proof.
  intros w. unfold range. rewrite in_map_iff. split.
  - intros [n [<- Hn]]. apply in_seq in Hn. lia.
  - intros H. exists (Z.to_nat w). split; [lia | apply in_seq; lia].
Qed.

Lemma forall_range : forall P : Z -> bool,
  forallb P range = true -> forall w, 1 <= w <= 350 -> P w = true.
Proof.
  intros P H w Hw. rewrite forallb_forall in H. apply H. apply in_range. exact Hw.
Qed.

(* ---------- bands ---------- *)

(* Every valid score is in exactly one band, and band names that band. *)
Theorem every_score_in_exactly_one_band :
  forall w, valid w ->
    inBand w (band w) /\ (forall b, inBand w b -> b = band w).
Proof.
  intros w Hw. unfold valid, inBand, band in *.
  split.
  - zl.
  - intros b Hb. zl.
Qed.

(* The boundaries are 70/71, 140/141, 210/211 and 280/281. *)
Theorem band_boundaries :
  band 1 = 1 /\ band 70 = 1 /\ band 71 = 2 /\ band 140 = 2 /\ band 141 = 3 /\
  band 210 = 3 /\ band 211 = 4 /\ band 280 = 4 /\ band 281 = 5 /\ band 350 = 5.
Proof. repeat split; reflexivity. Qed.

(* 0 and 351 are not valid scores and are in no band. *)
Theorem zero_and_351_invalid :
  ~ valid 0 /\ ~ valid 351 /\ (forall b, ~ inBand 0 b) /\ (forall b, ~ inBand 351 b).
Proof.
  unfold valid, inBand. repeat split; intros; zl.
Qed.

(* ---------- serialization ---------- *)

(* Parsing the serialized form of any valid score gives the score back. *)
Theorem parse_serialize :
  forall w, valid w -> parse (serialize w) = Some w.
Proof.
  intros w Hw. unfold valid in Hw.
  pose proof (forall_range
    (fun w => match parse (serialize w) with Some v => v =? w | None => false end)
    ltac:(vm_compute; reflexivity) w Hw) as H.
  cbv beta in H.
  destruct (parse (serialize w)) as [v|]; [|discriminate].
  apply Z.eqb_eq in H. subst. reflexivity.
Qed.

(* ---------- aggregate ---------- *)

(* The rounded mean of any two valid scores is a valid score. *)
Theorem aggregate2_valid :
  forall a b, valid a -> valid b -> valid (roundDiv (a + b) 2).
Proof. unfold valid, roundDiv. intros a b Ha Hb.
  replace (2 * 2) with 4 by reflexivity. zl. Qed.

(* For every n >= 1 and every sum s with n <= s <= 350 n, the rounded mean s / n
   is between 1 and 350. *)
Theorem roundDiv_mean_bounds :
  forall s n, 1 <= n -> n <= s -> s <= 350 * n -> 1 <= roundDiv s n <= 350.
Proof.
  intros s n Hn H1 H2. unfold roundDiv.
  pose proof (Z.div_mod (2 * s + n) (2 * n) ltac:(lia)) as Hdm.
  pose proof (Z.mod_pos_bound (2 * s + n) (2 * n) ltac:(lia)) as Hb.
  set (r := (2 * s + n) / (2 * n)) in *.
  set (m := (2 * s + n) mod (2 * n)) in *.
  split.
  - destruct (Z_lt_ge_dec r 1) as [Hr | Hr]; [|lia].
    assert (n * r <= 0) by (apply Z.mul_nonneg_nonpos; lia).
    nia.
  - destruct (Z_le_gt_dec r 350) as [Hr | Hr]; [lia|].
    assert (n * 351 <= n * r) by (apply Z.mul_le_mono_nonneg_l; lia).
    nia.
Qed.

Lemma sumZ_bounds :
  forall xs, Forall valid xs -> Z.of_nat (length xs) <= sumZ xs <= 350 * Z.of_nat (length xs).
Proof.
  induction xs as [|x t IH]; intros H.
  - simpl. lia.
  - inversion H as [|? ? Hx Ht]; subst. specialize (IH Ht).
    unfold valid in Hx. unfold sumZ in *. cbn [fold_right length]. lia.
Qed.

(* The rounded mean of a non-empty list of valid scores is a valid score. *)
Theorem aggregate_valid :
  forall xs, xs <> [] -> Forall valid xs -> valid (aggregate xs).
Proof.
  intros xs Hne H. unfold aggregate, valid.
  pose proof (sumZ_bounds xs H) as [B1 B2].
  destruct xs as [|x t]; [exfalso; apply Hne; reflexivity|].
  apply roundDiv_mean_bounds; [cbn [length]; lia | exact B1 | exact B2].
Qed.

(* ---------- conversion from another scale ---------- *)

(* from_scale gives a valid score for every M > 0 and every S from 0 to M. *)
Theorem fromScale_valid :
  forall s m, 0 < m -> 0 <= s <= m -> valid (fromScale s m).
Proof.
  intros s m Hm Hs. unfold fromScale, valid, roundDiv.
  pose proof (Z.div_mod (2 * (350 * s) + m) (2 * m) ltac:(lia)) as Hdm.
  pose proof (Z.mod_pos_bound (2 * (350 * s) + m) (2 * m) ltac:(lia)) as Hb.
  set (r := (2 * (350 * s) + m) / (2 * m)) in *.
  set (k := (2 * (350 * s) + m) mod (2 * m)) in *.
  assert (350 * s <= 350 * m) by lia.
  destruct (Z_le_gt_dec r 350) as [Hr | Hr].
  - lia.
  - assert (m * 351 <= m * r) by (apply Z.mul_le_mono_nonneg_l; lia).
    nia.
Qed.

(* ---------- rounded variants never land on a half ---------- *)

(* For scores 1 to 350, none of quarter-star (4w/70), half-star (2w/70),
   one-decimal 10-point (10w/35) or integer 100-point (2w/7) is exactly on a half. *)
Theorem no_exact_halves :
  forall w, valid w ->
    ~ isHalf (4 * w) 70 /\ ~ isHalf (2 * w) 70 /\
    ~ isHalf (10 * w) 35 /\ ~ isHalf (2 * w) 7.
Proof.
  unfold valid, isHalf. intros w Hw. repeat split; intros H; zl.
Qed.

(* ---------- quarter stars ---------- *)

(* The clamp changes the quarter-star result exactly for the scores 1 to 8. *)
Theorem clamp_changes_exactly_1_to_8 :
  forall w, valid w -> (qOf w <> qRaw w <-> w <= 8).
Proof.
  unfold valid, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* Quarter units of a valid score are 1 to 20. *)
Theorem quarter_units_in_range :
  forall w, valid w -> 1 <= qOf w <= 20.
Proof.
  unfold valid, qOf. intros w Hw. zl.
Qed.

(* ---------- the quarter-star round trip ---------- *)

(* The naive claim is false: 71 is Fair, its round trip is 70, which is Poor. *)
Theorem naive_round_trip_fails :
  rt 71 = 70 /\ band 71 = 2 /\ band (rt 71) = 1.
Proof. repeat split; reflexivity. Qed.

(* The round trip returns a valid score. *)
Theorem round_trip_valid :
  forall w, valid w -> valid (rt w).
Proof.
  unfold valid, rt, back, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* The band changes exactly for 71..78, 141..148, 211..218 and 281..288. *)
Theorem band_changes_exactly_on_32_scores :
  forall w, valid w -> (band (rt w) <> band w <-> changed w).
Proof.
  unfold valid, changed, band, rt, back, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* There are exactly 32 such scores. *)
Theorem band_change_count :
  length (filter (fun w => negb (band (rt w) =? band w)) range) = 32%nat.
Proof. vm_compute. reflexivity. Qed.

(* Whenever the band changes, it moves to the band directly below. *)
Theorem change_is_to_the_band_below :
  forall w, valid w -> band (rt w) <> band w -> band (rt w) = band w - 1.
Proof.
  unfold valid, band, rt, back, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* The band never moves by more than one. *)
Theorem round_trip_band_within_one :
  forall w, valid w -> band w - 1 <= band (rt w) <= band w + 1.
Proof.
  unfold valid, band, rt, back, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* The round trip keeps the quarter units: converting again gives the same value. *)
Theorem round_trip_keeps_quarter_units :
  forall w, valid w -> qOf (rt w) = qOf w.
Proof.
  unfold valid, rt, back, qOf, qRaw, roundDiv. intros w Hw. zl.
Qed.

(* ---------- no axioms and no admitted proofs ---------- *)

Print Assumptions every_score_in_exactly_one_band.
Print Assumptions band_boundaries.
Print Assumptions zero_and_351_invalid.
Print Assumptions parse_serialize.
Print Assumptions aggregate2_valid.
Print Assumptions roundDiv_mean_bounds.
Print Assumptions aggregate_valid.
Print Assumptions fromScale_valid.
Print Assumptions no_exact_halves.
Print Assumptions clamp_changes_exactly_1_to_8.
Print Assumptions quarter_units_in_range.
Print Assumptions naive_round_trip_fails.
Print Assumptions round_trip_valid.
Print Assumptions band_changes_exactly_on_32_scores.
Print Assumptions band_change_count.
Print Assumptions change_is_to_the_band_below.
Print Assumptions round_trip_band_within_one.
Print Assumptions round_trip_keeps_quarter_units.
