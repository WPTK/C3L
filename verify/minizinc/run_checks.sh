#!/usr/bin/env bash
# Run every MiniZinc model. Each counterexample search must print =====UNSATISFIABLE=====.
# Usage: verify/minizinc/run_checks.sh   (needs `minizinc` on PATH)
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
solver="${MZN_SOLVER:-gecode}"
fail=0
for m in p1_one_band p2_boundaries p3_parse_serialize p4_mean p5_from_scale p6_no_half p7_clamp p8_round_trip; do
  out="$(minizinc --solver "$solver" "$here/$m.mzn" 2>&1)"
  if grep -q '=====UNSATISFIABLE=====' <<<"$out"; then
    echo "ok   $m: UNSATISFIABLE"
  else
    echo "FAIL $m:"
    echo "$out" | head -5
    fail=1
  fi
done
out="$(minizinc --solver "$solver" "$here/negative_control.mzn" 2>&1)"
if grep -q -- '----------' <<<"$out"; then
  echo "ok   negative_control: a counterexample was found"
else
  echo "FAIL negative_control: $out"
  fail=1
fi
out="$(minizinc --solver "$solver" "$here/count_changed.mzn" 2>&1)"
if grep -q '^changed = 32$' <<<"$out"; then
  echo "ok   count_changed: 32"
else
  echo "FAIL count_changed: $out"
  fail=1
fi
exit "$fail"
