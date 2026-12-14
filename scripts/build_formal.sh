#!/usr/bin/env bash
# Run every Alloy command and build the Lean proofs.
#
# Needs: java and elan on PATH, and $ALLOY_JAR set to org.alloytools.alloy.dist.jar
# (Alloy 6.2.0 release). Exits non-zero if an Alloy check finds a counterexample,
# if an Alloy run finds no instance, or if Lean fails.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# ---- Alloy invocation (the only place that depends on the Alloy CLI) ----
# Alloy 6.2.0 prints one result line per command on stderr, so it is merged into stdout:
#   00. check EveryScoreInExactlyOneBand   0   UNSAT
#   06. run   NaiveRoundTripBandCounterexample   0   1/1   SAT
run_alloy() {
  local out
  out="$(mktemp -d)"
  java -jar "$ALLOY_JAR" exec -f -t text -o "$out" "$root/alloy/c3l.als" 2>&1
  rm -rf "$out"
}

: "${ALLOY_JAR:?set ALLOY_JAR to the path of org.alloytools.alloy.dist.jar}"

echo "== Alloy =="
alloy_output="$(run_alloy)"
echo "$alloy_output"

status=0
count=0
while read -r _ kind name rest; do
  result="${rest##* }"
  count=$((count + 1))
  case "$kind:$result" in
    check:UNSAT) ;;  # no counterexample, as expected
    run:SAT) ;;      # instance found, as expected
    *)
      echo "FAIL: $kind $name gave $result" >&2
      status=1
      ;;
  esac
done < <(echo "$alloy_output" | grep -E '^[0-9]+\. (check|run) ')

if [ "$count" -eq 0 ]; then
  echo "FAIL: no Alloy command results were read" >&2
  status=1
fi
[ "$status" -eq 0 ] || exit "$status"

echo "== Lean =="
cd "$root/lean"
lake build

echo "All formal checks passed."
