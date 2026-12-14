/* CBMC harnesses for the C3L facts. One harness per fact; run each with
 *   cbmc harnesses.c --function <name> ...   (see run_checks.sh)
 * Every harness takes nondeterministic inputs restricted only by the stated range, so a
 * successful run covers every value in that range, not a sample. */
#include "c3l.h"

int nondet_int(void);

/* P1: every score is in exactly one band, and band() names it. */
void h_p1_one_band(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  int count = 0;
  for (int b = 1; b <= 5; b++) count += in_band(w, b);
  __CPROVER_assert(count == 1, "exactly one band");
  __CPROVER_assert(1 <= band(w) && band(w) <= 5, "band number is 1..5");
  __CPROVER_assert(in_band(w, band(w)), "band() names the band the score is in");
}

/* P2: the boundaries, and 0 and 351 are not scores. */
void h_p2_boundaries(void) {
  __CPROVER_assert(band(1) == 1 && band(70) == 1, "70 is Poor");
  __CPROVER_assert(band(71) == 2 && band(140) == 2, "71 and 140 are Fair");
  __CPROVER_assert(band(141) == 3 && band(210) == 3, "141 and 210 are Average");
  __CPROVER_assert(band(211) == 4 && band(280) == 4, "211 and 280 are Good");
  __CPROVER_assert(band(281) == 5 && band(350) == 5, "281 and 350 are Excellent");
  __CPROVER_assert(!is_valid(0) && !is_valid(351), "0 and 351 are not scores");
}

/* P3: parse(serialize(w)) = w, over real character buffers. */
void h_p3_parse_serialize(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  char buf[8];
  int len = serialize(w, buf);
  __CPROVER_assert(len >= 5 && len <= 7, "length fits the buffer");
  __CPROVER_assert(parse(buf, len) == w, "parse(serialize(w)) = w");
}

/* P3b: parse accepts only canonical strings. Any 7-byte string either is rejected or is
 * the serialization of the score it returns. */
void h_p3b_parse_canonical(void) {
  char buf[8];
  int len = nondet_int();
  __CPROVER_assume(0 <= len && len <= 7);
  int v = parse(buf, len);
  if (v != 0) {
    __CPROVER_assert(1 <= v && v <= 350, "parsed value is a score");
    char out[8];
    int n = serialize(v, out);
    __CPROVER_assert(n == len, "same length");
    for (int i = 0; i < 7; i++)
      if (i < len) __CPROVER_assert(out[i] == buf[i], "same characters");
  }
}

/* P4: the rounded mean of n scores is a score. Two scores, and any n up to 1000
 * through the sum, which is the only thing the mean depends on. */
void h_p4_mean_two(void) {
  int a = nondet_int(), b = nondet_int();
  __CPROVER_assume(1 <= a && a <= 350);
  __CPROVER_assume(1 <= b && b <= 350);
  __CPROVER_assert(is_valid(rdiv(a + b, 2)), "mean of two is a score");
}

void h_p4_mean_n(void) {
  int n = nondet_int(), s = nondet_int();
  __CPROVER_assume(1 <= n && n <= 1000);
  __CPROVER_assume(n <= s && s <= 350 * n);
  __CPROVER_assert(is_valid(rdiv(s, n)), "mean of n scores is a score");
}

/* P5: from_scale is a score for every maximum 1..100000 and value 0..maximum. */
void h_p5_from_scale(void) {
  int m = nondet_int(), s = nondet_int();
  __CPROVER_assume(1 <= m && m <= 100000);
  __CPROVER_assume(0 <= s && s <= m);
  __CPROVER_assert(is_valid(from_scale(s, m)), "from_scale is a score");
}

/* P6: no rounded variant lands exactly on a half. */
void h_p6_no_half(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  __CPROVER_assert(!on_half(2, 70, w), "half-star");
  __CPROVER_assert(!on_half(4, 70, w), "quarter-star");
  __CPROVER_assert(!on_half(10, 35, w), "10-point");
  __CPROVER_assert(!on_half(2, 7, w), "100-point");
}

/* P7: the clamp changes the result exactly for scores 1..8; units are 1..20. */
void h_p7_clamp(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  int changed = q_units(w) != q_raw(w);
  __CPROVER_assert(changed == (w <= 8), "clamp changes exactly 1..8");
  __CPROVER_assert(1 <= q_units(w) && q_units(w) <= 20, "units are 1..20");
  __CPROVER_assert(q_raw(w) <= 20, "the upper clamp never applies");
}

/* P8: the round trip is a score; the band changes exactly on the 32-score change set,
 * and a change always goes to the band below. */
void h_p8_round_trip(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  int r = round_trip(w);
  __CPROVER_assert(is_valid(r), "round trip is a score");
  int changed = band(r) != band(w);
  __CPROVER_assert(changed == in_change_set(w), "band changes exactly on the change set");
  if (changed) __CPROVER_assert(band(r) == band(w) - 1, "always the band below");
}

/* P8b: exactly 32 scores change band (a loop over all 350 scores). */
void h_p8b_count_32(void) {
  int count = 0;
  for (int w = 1; w <= 350; w++)
    if (band(round_trip(w)) != band(w)) count++;
  __CPROVER_assert(count == 32, "exactly 32 scores change band");
}

/* Negative control: a false claim, so cbmc must report VERIFICATION FAILED. */
void h_neg_false_claim(void) {
  int w = nondet_int();
  __CPROVER_assume(1 <= w && w <= 350);
  __CPROVER_assert(band(round_trip(w)) == band(w), "naive round trip keeps the band (false)");
}
