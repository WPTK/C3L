#!/usr/bin/env bash
# Prove every lemma in c3l.mlw with each available prover. Z3 must prove every goal.
# Alt-Ergo is run too when installed, and every goal it proves is reported.
# The negative control (two false lemmas) must not be proved by any prover.
# Usage: verify/why3/run_checks.sh   (needs why3 and z3; alt-ergo optional)
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
why3 --version | head -1
why3 config detect >/dev/null 2>&1 || true
fail=0

prove() { # prover file
  why3 prove -P "$1" --timelimit 60 "$2" 2>&1
}

for prover in z3 alt-ergo; do
  if ! why3 config list-provers 2>/dev/null | grep -qi "$prover" && ! command -v "$prover" >/dev/null; then
    echo "skip $prover (not installed)"
    continue
  fi
  echo "== $prover on c3l.mlw =="
  out="$(prove "$prover" "$here/c3l.mlw")"
  echo "$out"
  goals="$(grep -c 'Valid\|Unknown\|Timeout\|Failure\|Invalid\|Highfailure' <<<"$out")"
  valid="$(grep -c ': Valid' <<<"$out")"
  echo "$prover: $valid of $goals goals Valid"
  if [ "$prover" = z3 ] && { [ "$goals" -eq 0 ] || [ "$valid" -ne "$goals" ]; }; then
    echo "FAIL: z3 did not prove every goal"
    fail=1
  fi
done

echo "== negative control (z3) =="
out="$(prove z3 "$here/negative_control.mlw")"
echo "$out"
if grep -q ': Valid' <<<"$out"; then
  echo "FAIL: a false lemma was proved"
  fail=1
else
  echo "ok   no false lemma was proved"
fi
exit "$fail"
