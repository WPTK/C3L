#!/usr/bin/env bash
# Run the five extra formal checks: TLA+ (TLC), Rocq, Isabelle/HOL, Dafny, Z3.
#
# Environment (each tool is found on PATH unless the variable is set):
#   TLA2TOOLS   path to tla2tools.jar (needs java)
#   ROCQ        rocq or coqc command         (default: rocq, else coqc)
#   ISABELLE    isabelle command             (default: isabelle)
#   DAFNY       dafny command                (default: dafny)
#   Z3          z3 command                   (default: z3)
#   ONLY        space-separated subset of: tla rocq isabelle dafny smt
# Exits non-zero if any selected check fails or its tool is missing.
set -uo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# ---- TLA+: TLC checks every ASSUME and the invariant Inv ----
check_tla() {
  : "${TLA2TOOLS:?set TLA2TOOLS to the path of tla2tools.jar}"
  local meta out
  meta="$(mktemp -d)"
  out="$(cd "$root/formal/tla" && java -cp "$TLA2TOOLS" tlc2.TLC -config C3L.cfg -metadir "$meta" C3L.tla 2>&1)"
  local code=$?
  rm -rf "$meta"
  echo "$out" | tail -n 6
  [ "$code" -eq 0 ] && echo "$out" | grep -q "No error has been found"
}

# ---- Rocq: compile, then require every Print Assumptions to be closed ----
check_rocq() {
  local cmd out
  if [ -n "${ROCQ:-}" ]; then cmd="$ROCQ"
  elif command -v rocq >/dev/null 2>&1; then cmd="rocq compile"
  else cmd="coqc"; fi
  local work
  work="$(mktemp -d)"
  cp "$root/formal/rocq/C3L.v" "$work/"
  out="$(cd "$work" && $cmd C3L.v 2>&1)" || { echo "$out"; rm -rf "$work"; return 1; }
  rm -rf "$work"
  local closed
  closed="$(echo "$out" | grep -c "Closed under the global context")"
  echo "Rocq: $closed theorems closed under the global context"
  if echo "$out" | grep -qE "^Axioms:|Error"; then echo "$out"; return 1; fi
  [ "$closed" -ge 18 ]
}

# ---- Isabelle/HOL: build the session in formal/isabelle ----
check_isabelle() {
  local cmd="${ISABELLE:-isabelle}"
  (cd "$root/formal/isabelle" && "$cmd" build -v -D .)
}

# ---- Dafny: verify with the bundled Z3 ----
check_dafny() {
  local cmd="${DAFNY:-dafny}"
  local out
  out="$("$cmd" verify "$root/formal/dafny/C3L.dfy" 2>&1)" || { echo "$out"; return 1; }
  echo "$out" | tail -n 3
  echo "$out" | grep -qE "[1-9][0-9]* verified, 0 errors"
}

# ---- SMT-LIB: run every script with Z3 and compare each expect: comment ----
check_smt() {
  bash "$root/formal/smt/run.sh"
}

status=0
for name in ${ONLY:-tla rocq isabelle dafny smt}; do
  echo "== $name =="
  if "check_$name"; then echo "PASS $name"; else echo "FAIL $name" >&2; status=1; fi
done
[ "$status" -eq 0 ] && echo "All extra formal checks passed."
exit "$status"
