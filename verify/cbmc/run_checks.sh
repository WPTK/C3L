#!/usr/bin/env bash
# Run every CBMC harness. Each must report VERIFICATION SUCCESSFUL; the negative control
# must report VERIFICATION FAILED.
# Usage: verify/cbmc/run_checks.sh   (needs `cbmc` and a C compiler on PATH)
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
flags=(--bounds-check --pointer-check --signed-overflow-check --div-by-zero-check
       --unwinding-assertions)
fail=0

run() { # name unwind expected
  local out
  out="$(cbmc "$here/harnesses.c" --function "$1" --unwind "$2" "${flags[@]}" 2>&1)"
  if grep -q "VERIFICATION $3" <<<"$out"; then
    echo "ok   $1: VERIFICATION $3"
  else
    echo "FAIL $1: expected VERIFICATION $3"
    echo "$out" | tail -15
    fail=1
  fi
}

for h in h_p1_one_band h_p2_boundaries h_p3_parse_serialize h_p3b_parse_canonical \
         h_p4_mean_two h_p4_mean_n h_p5_from_scale h_p6_no_half h_p7_clamp h_p8_round_trip; do
  run "$h" 10 SUCCESSFUL
done
run h_p8b_count_32 352 SUCCESSFUL
run h_neg_false_claim 10 FAILED
exit "$fail"
