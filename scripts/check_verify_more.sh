#!/usr/bin/env bash
# Run the checks of the eight verification tools under verify/.
#
# Usage: scripts/check_verify_more.sh [tool ...]     (default: every tool)
#   tools: hypothesis clingo minizinc cbmc kani why3 agda spark
#
# Each tool has one function below. The tool itself must be installed and on PATH; the
# install commands are in .github/workflows/verify-more.yml. Exits non-zero if any
# selected tool fails or is missing.
set -uo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# ---- hypothesis: property tests and exhaustive enumeration (python -m pytest) ----
check_hypothesis() {
  python -m pytest "$root/verify/hypothesis" -q -p no:cacheprovider
}

# ---- clingo: ASP programs; every fact must be UNSATISFIABLE, controls SATISFIABLE ----
check_clingo() {
  python "$root/verify/clingo/run_checks.py"
}

# ---- minizinc: counterexample searches; every one must be UNSATISFIABLE ----
check_minizinc() {
  minizinc --version
  bash "$root/verify/minizinc/run_checks.sh"
}

# ---- cbmc: one harness per fact; each must report VERIFICATION SUCCESSFUL ----
check_cbmc() {
  cbmc --version
  bash "$root/verify/cbmc/run_checks.sh"
}

# ---- kani: cargo kani over every #[kani::proof] harness ----
check_kani() {
  cargo kani --version
  bash "$root/verify/kani/run_checks.sh"
}

# ---- why3: why3 prove with Z3 (and Alt-Ergo when installed) ----
check_why3() {
  bash "$root/verify/why3/run_checks.sh"
}

# ---- agda: type-check C3L.agda with --safe ----
check_agda() {
  bash "$root/verify/agda/run_checks.sh"
}

# ---- spark: gnatprove when available, and always the executable assertions ----
check_spark() {
  bash "$root/verify/spark/run_checks.sh"
}

all_tools=(hypothesis clingo minizinc cbmc kani why3 agda spark)
tools=("$@")
[ "${#tools[@]}" -eq 0 ] && tools=("${all_tools[@]}")

status=0
for tool in "${tools[@]}"; do
  case " ${all_tools[*]} " in
    *" $tool "*) ;;
    *) echo "unknown tool: $tool" >&2; exit 2 ;;
  esac
  echo "=============== $tool ==============="
  if "check_$tool"; then
    echo "PASS $tool"
  else
    echo "FAIL $tool"
    status=1
  fi
done
exit "$status"
