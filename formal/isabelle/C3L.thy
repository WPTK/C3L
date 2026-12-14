(*  C3L, the 350-point rating scale, in Isabelle/HOL.
    Author: WPTK. License: MIT.

    Everything is over int with explicit integer formulas. Round half up of a / b
    is (2a + b) div (2b). Facts about the scores 1 to 350 are proved by `eval`,
    which evaluates a decidable statement for every score with the code
    generator. The rounded mean (any list) and from_scale (any M > 0) are proved
    for all inputs by ordinary proof. There is no `sorry`. *)

theory C3L
  imports Main
begin

section \<open>Definitions\<close>

text \<open>Round half up of a / b.\<close>
definition round_div :: "int \<Rightarrow> int \<Rightarrow> int" where
  "round_div a b = (2 * a + b) div (2 * b)"

text \<open>A valid score is an integer from 1 to 350.\<close>
definition valid :: "int \<Rightarrow> bool" where
  "valid w \<longleftrightarrow> 1 \<le> w \<and> w \<le> 350"

text \<open>Band number 1 (Poor) to 5 (Excellent): ceil(w / 70).\<close>
definition band :: "int \<Rightarrow> int" where
  "band w = (w + 69) div 70"

text \<open>Band b holds the scores (b - 1) * 70 + 1 up to b * 70.\<close>
definition in_band :: "int \<Rightarrow> int \<Rightarrow> bool" where
  "in_band w b \<longleftrightarrow> 1 \<le> b \<and> b \<le> 5 \<and> (b - 1) * 70 < w \<and> w \<le> b * 70"

text \<open>from_scale: round(350 S / M), at least 1.\<close>
definition from_scale :: "int \<Rightarrow> int \<Rightarrow> int" where
  "from_scale s m = max 1 (round_div (350 * s) m)"

text \<open>a / b is exactly a whole number plus one half.\<close>
definition is_half :: "int \<Rightarrow> int \<Rightarrow> bool" where
  "is_half a b \<longleftrightarrow> (2 * a) mod (2 * b) = b"

text \<open>Quarter-star units before the clamp: round(4w / 70).\<close>
definition q_raw :: "int \<Rightarrow> int" where
  "q_raw w = round_div (4 * w) 70"

text \<open>Quarter units, clamped to 1 through 20.\<close>
definition q_of :: "int \<Rightarrow> int" where
  "q_of w = min 20 (max 1 (q_raw w))"

text \<open>From q quarter units back to a score: max(1, round(350 q / 20)).\<close>
definition from_quarter :: "int \<Rightarrow> int" where
  "from_quarter q = max 1 (round_div (350 * q) 20)"

text \<open>The round trip: score, quarter stars, score.\<close>
definition rt :: "int \<Rightarrow> int" where
  "rt w = from_quarter (q_of w)"

text \<open>The 32 scores whose band changes.\<close>
definition changed :: "int \<Rightarrow> bool" where
  "changed w \<longleftrightarrow> (71 \<le> w \<and> w \<le> 78) \<or> (141 \<le> w \<and> w \<le> 148) \<or>
                (211 \<le> w \<and> w \<le> 218) \<or> (281 \<le> w \<and> w \<le> 288)"

text \<open>Serialization, over the digits of the numerator, most significant first.
  The constant suffix "/350" is the same for every score and is not modelled.\<close>
definition serialize :: "int \<Rightarrow> int list" where
  "serialize w =
     (if w < 10 then [w]
      else if w < 100 then [w div 10, w mod 10]
      else [w div 100, (w div 10) mod 10, w mod 10])"

definition fold_digits :: "int list \<Rightarrow> int \<Rightarrow> int" where
  "fold_digits ds acc = foldl (\<lambda>a d. a * 10 + d) acc ds"

definition all_digits :: "int list \<Rightarrow> bool" where
  "all_digits ds \<longleftrightarrow> list_all (\<lambda>d. 0 \<le> d \<and> d \<le> 9) ds"

text \<open>Parse: 1 to 3 digits, no leading zero, value 1..350.\<close>
definition parse :: "int list \<Rightarrow> int option" where
  "parse ds =
     (if 1 \<le> length ds \<and> length ds \<le> 3 \<and> all_digits ds \<and> hd ds \<noteq> 0 \<and>
         1 \<le> fold_digits ds 0 \<and> fold_digits ds 0 \<le> 350
      then Some (fold_digits ds 0) else None)"

text \<open>Aggregate of a list: the mean rounded half up.\<close>
definition aggregate :: "int list \<Rightarrow> int" where
  "aggregate xs = round_div (sum_list xs) (int (length xs))"

section \<open>Bands\<close>

text \<open>Every valid score is in exactly one band, and `band` names that band.\<close>
theorem every_score_in_exactly_one_band:
  "valid w \<Longrightarrow> length (filter (in_band w) [1..5]) = 1 \<and> in_band w (band w)"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. length (filter (in_band w) [1..5]) = 1 \<and> in_band w (band w)"
    by eval
  with w show ?thesis by blast
qed

text \<open>The boundaries are 70/71, 140/141, 210/211 and 280/281.\<close>
theorem band_boundaries:
  "band 1 = 1 \<and> band 70 = 1 \<and> band 71 = 2 \<and> band 140 = 2 \<and> band 141 = 3 \<and>
   band 210 = 3 \<and> band 211 = 4 \<and> band 280 = 4 \<and> band 281 = 5 \<and> band 350 = 5"
  unfolding band_def by eval

text \<open>0 and 351 are not valid scores and are in no band.\<close>
theorem zero_and_351_invalid:
  "\<not> valid 0 \<and> \<not> valid 351 \<and> (\<forall>b \<in> set [1..5]. \<not> in_band 0 b \<and> \<not> in_band 351 b)"
  unfolding valid_def by eval

section \<open>Serialization\<close>

text \<open>Parsing the serialized form of any valid score gives the score back.\<close>
theorem parse_serialize:
  "valid w \<Longrightarrow> parse (serialize w) = Some w"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. parse (serialize w) = Some w" by eval
  with w show ?thesis by blast
qed

section \<open>Aggregate\<close>

text \<open>The rounded mean of any two valid scores is a valid score.\<close>
theorem aggregate2_valid:
  "valid a \<Longrightarrow> valid b \<Longrightarrow> valid (round_div (a + b) 2)"
  unfolding valid_def round_div_def by presburger

text \<open>For every n >= 1 and every sum s with n <= s <= 350 n, the rounded mean s / n
  is between 1 and 350.\<close>
theorem round_div_mean_bounds:
  fixes s n :: int
  assumes n1: "1 \<le> n" and s1: "n \<le> s" and s2: "s \<le> 350 * n"
  shows "1 \<le> round_div s n \<and> round_div s n \<le> 350"
proof -
  have n0: "0 \<le> n" using n1 by linarith
  have n2: "0 < 2 * n" using n1 by linarith
  let ?q = "(2 * s + n) div (2 * n)"
  let ?m = "(2 * s + n) mod (2 * n)"
  have eq: "?q * (2 * n) + ?m = 2 * s + n" by (rule div_mult_mod_eq)
  have eq2: "2 * (n * ?q) + ?m = 2 * s + n" using eq by (simp add: algebra_simps)
  have m0: "0 \<le> ?m" by (rule pos_mod_sign[OF n2])
  have m1: "?m < 2 * n" by (rule pos_mod_bound[OF n2])
  have lo: "1 \<le> ?q"
  proof (rule ccontr)
    assume "\<not> 1 \<le> ?q"
    hence q0: "?q \<le> 0" by linarith
    have "n * ?q \<le> 0" by (rule mult_nonneg_nonpos[OF n0 q0])
    thus False using eq2 m1 s1 n1 by linarith
  qed
  have hi: "?q \<le> 350"
  proof (rule ccontr)
    assume "\<not> ?q \<le> 350"
    hence q1: "351 \<le> ?q" by linarith
    have "n * 351 \<le> n * ?q" by (rule mult_left_mono[OF q1 n0])
    thus False using eq2 m0 s2 n1 by linarith
  qed
  show ?thesis unfolding round_div_def using lo hi by blast
qed

lemma sum_list_bounds:
  assumes "\<forall>x \<in> set xs. valid x"
  shows "int (length xs) \<le> sum_list xs \<and> sum_list xs \<le> 350 * int (length xs)"
  using assms
proof (induction xs)
  case Nil
  then show ?case by simp
next
  case (Cons x t)
  have vx: "valid x" and vt: "\<forall>y \<in> set t. valid y" using Cons.prems by auto
  have x1: "1 \<le> x" and x2: "x \<le> 350" using vx by (simp_all add: valid_def)
  have ih: "int (length t) \<le> sum_list t \<and> sum_list t \<le> 350 * int (length t)"
    by (rule Cons.IH[OF vt])
  have ih1: "int (length t) \<le> sum_list t" using ih by blast
  have ih2: "sum_list t \<le> 350 * int (length t)" using ih by blast
  have l: "int (length (x # t)) = 1 + int (length t)" by simp
  have s: "sum_list (x # t) = x + sum_list t" by simp
  show ?case
  proof (rule conjI)
    show "int (length (x # t)) \<le> sum_list (x # t)" using l s ih1 x1 by linarith
  next
    show "sum_list (x # t) \<le> 350 * int (length (x # t))" using l s ih2 x2 by linarith
  qed
qed

text \<open>The rounded mean of a non-empty list of valid scores is a valid score.\<close>
theorem aggregate_valid:
  assumes ne: "xs \<noteq> []" and v: "\<forall>x \<in> set xs. valid x"
  shows "valid (aggregate xs)"
proof -
  have b: "int (length xs) \<le> sum_list xs \<and> sum_list xs \<le> 350 * int (length xs)"
    by (rule sum_list_bounds[OF v])
  have n: "1 \<le> int (length xs)" using ne by (cases xs) auto
  have m: "1 \<le> round_div (sum_list xs) (int (length xs)) \<and>
           round_div (sum_list xs) (int (length xs)) \<le> 350"
    by (rule round_div_mean_bounds[OF n conjunct1[OF b] conjunct2[OF b]])
  show ?thesis unfolding aggregate_def valid_def by (rule m)
qed

section \<open>Conversion from another scale\<close>

text \<open>from_scale gives a valid score for every M > 0 and every S from 0 to M.\<close>
theorem from_scale_valid:
  fixes s m :: int
  assumes m0: "0 < m" and s0: "0 \<le> s" and s1: "s \<le> m"
  shows "valid (from_scale s m)"
proof -
  have m1: "0 \<le> m" using m0 by linarith
  have m2: "0 < 2 * m" using m0 by linarith
  let ?q = "(2 * (350 * s) + m) div (2 * m)"
  let ?r = "(2 * (350 * s) + m) mod (2 * m)"
  have eq: "?q * (2 * m) + ?r = 2 * (350 * s) + m" by (rule div_mult_mod_eq)
  have eq2: "2 * (m * ?q) + ?r = 2 * (350 * s) + m" using eq by (simp add: algebra_simps)
  have r0: "0 \<le> ?r" by (rule pos_mod_sign[OF m2])
  have hi: "?q \<le> 350"
  proof (rule ccontr)
    assume "\<not> ?q \<le> 350"
    hence q1: "351 \<le> ?q" by linarith
    have "m * 351 \<le> m * ?q" by (rule mult_left_mono[OF q1 m1])
    thus False using eq2 r0 s1 m0 by linarith
  qed
  show ?thesis unfolding from_scale_def round_div_def valid_def
    using hi by (auto simp add: max_def)
qed

section \<open>Rounded variants never land on a half\<close>

text \<open>For scores 1 to 350, none of quarter-star (4w/70), half-star (2w/70),
  one-decimal 10-point (10w/35) or integer 100-point (2w/7) is exactly on a half.\<close>
theorem no_exact_halves:
  "valid w \<Longrightarrow>
     \<not> is_half (4 * w) 70 \<and> \<not> is_half (2 * w) 70 \<and>
     \<not> is_half (10 * w) 35 \<and> \<not> is_half (2 * w) 7"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350].
     \<not> is_half (4 * w) 70 \<and> \<not> is_half (2 * w) 70 \<and>
     \<not> is_half (10 * w) 35 \<and> \<not> is_half (2 * w) 7" by eval
  with w show ?thesis by blast
qed

section \<open>Quarter stars\<close>

text \<open>The clamp changes the quarter-star result exactly for the scores 1 to 8.\<close>
theorem clamp_changes_exactly_1_to_8:
  "valid w \<Longrightarrow> (q_of w \<noteq> q_raw w) = (w \<le> 8)"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. (q_of w \<noteq> q_raw w) = (w \<le> 8)" by eval
  with w show ?thesis by blast
qed

text \<open>Quarter units of a valid score are 1 to 20.\<close>
theorem quarter_units_in_range:
  "valid w \<Longrightarrow> 1 \<le> q_of w \<and> q_of w \<le> 20"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. 1 \<le> q_of w \<and> q_of w \<le> 20" by eval
  with w show ?thesis by blast
qed

section \<open>The quarter-star round trip\<close>

text \<open>The naive claim is false: 71 is Fair, its round trip is 70, which is Poor.\<close>
theorem naive_round_trip_fails:
  "rt 71 = 70 \<and> band 71 = 2 \<and> band (rt 71) = 1"
  unfolding rt_def band_def by eval

text \<open>The round trip returns a valid score.\<close>
theorem round_trip_valid:
  "valid w \<Longrightarrow> valid (rt w)"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. valid (rt w)" by eval
  with w show ?thesis by blast
qed

text \<open>The band changes exactly for 71..78, 141..148, 211..218 and 281..288.\<close>
theorem band_changes_exactly_on_32_scores:
  "valid w \<Longrightarrow> (band (rt w) \<noteq> band w) = changed w"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. (band (rt w) \<noteq> band w) = changed w" by eval
  with w show ?thesis by blast
qed

text \<open>There are exactly 32 such scores.\<close>
theorem band_change_count:
  "length (filter (\<lambda>w. band (rt w) \<noteq> band w) [1..350]) = 32"
  by eval

text \<open>Whenever the band changes, it moves to the band directly below.\<close>
theorem change_is_to_the_band_below:
  "valid w \<Longrightarrow> band (rt w) \<noteq> band w \<Longrightarrow> band (rt w) = band w - 1"
proof -
  assume v: "valid w" and ne: "band (rt w) \<noteq> band w"
  from v have w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. band (rt w) \<noteq> band w \<longrightarrow> band (rt w) = band w - 1" by eval
  with w ne show ?thesis by blast
qed

text \<open>The band never moves by more than one.\<close>
theorem round_trip_band_within_one:
  "valid w \<Longrightarrow> band w - 1 \<le> band (rt w) \<and> band (rt w) \<le> band w + 1"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. band w - 1 \<le> band (rt w) \<and> band (rt w) \<le> band w + 1" by eval
  with w show ?thesis by blast
qed

text \<open>The round trip keeps the quarter units: converting again gives the same value.\<close>
theorem round_trip_keeps_quarter_units:
  "valid w \<Longrightarrow> q_of (rt w) = q_of w"
proof -
  assume v: "valid w"
  hence w: "w \<in> set [1..350]" by (simp add: valid_def set_upto)
  have "\<forall>w \<in> set [1..350]. q_of (rt w) = q_of w" by eval
  with w show ?thesis by blast
qed

end
