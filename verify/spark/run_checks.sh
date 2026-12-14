#!/usr/bin/env bash
# 1. Compile with GNAT (-gnata) and run check_all, which checks every contract and every
#    lemma postcondition at run time for all scores. Always runs.
# 2. Run GNATprove (full proof of the contracts) if `gnatprove` is on PATH, or if
#    `alr` is on PATH, through `alr exec`. If neither is available the script says so and
#    reports only the executable check.
# Usage: verify/spark/run_checks.sh
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$here"

run_prefix=()
have_prover=no
if command -v gnatprove >/dev/null 2>&1; then
  have_prover=yes
elif command -v alr >/dev/null 2>&1 && [ -n "${C3L_USE_ALIRE:-}" ]; then
  run_prefix=(alr -n exec --)
  have_prover=yes
fi

echo "== executable assertions (gnat -gnata) =="
"${run_prefix[@]}" gprbuild -P c3l_spark.gpr -p -q
./obj/check_all

if [ "$have_prover" = yes ]; then
  echo "== GNATprove =="
  "${run_prefix[@]}" gnatprove --version | head -1
  "${run_prefix[@]}" gnatprove -P c3l_spark.gpr -j0 2>&1 | tee /tmp/gnatprove.log
  if grep -qE "medium:|high:|error:" /tmp/gnatprove.log; then
    echo "FAIL: GNATprove reported unproved checks"
    exit 1
  fi
  echo "ok   GNATprove proved every check"
else
  echo "NOTE: gnatprove is not installed; only the executable assertions ran (no proof)."
fi
