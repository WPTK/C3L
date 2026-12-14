#!/usr/bin/env bash
# Run every Kani harness. `cargo kani` exits non-zero if any harness fails; this script
# also checks the summary line so a run that verified nothing is not reported as a pass.
# Usage: verify/kani/run_checks.sh   (needs `cargo kani`; install: cargo install --locked kani-verifier --version 0.68.0 && cargo kani setup)
set -uo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$here"
out="$(cargo kani 2>&1)"
status=$?
echo "$out" | grep -E "Checking harness|VERIFICATION|Complete" || true
if [ "$status" -ne 0 ]; then
  echo "FAIL: cargo kani exited with $status"
  echo "$out" | tail -40
  exit 1
fi
if ! grep -qE "Complete - 12 successfully verified harnesses, 0 failures, 12 total" <<<"$out"; then
  echo "FAIL: expected 12 verified harnesses"
  exit 1
fi
echo "ok   all 12 Kani harnesses verified"
