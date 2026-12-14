#!/usr/bin/env bash
# Run every SMT-LIB script with Z3 and compare the answers with the
# "; expect: sat|unsat" comments above each (check-sat), in order.
# Z3 is taken from $Z3, else `z3` on PATH. Exits non-zero on any mismatch.
set -uo pipefail
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
z3="${Z3:-z3}"
status=0
total=0
for f in "$dir"/*.smt2; do
  expected="$(grep -E '^; expect: (sat|unsat)$' "$f" | sed 's/^; expect: //' | tr -d '\r')"
  actual="$("$z3" -smt2 "$f" | tr -d '\r')"
  total=$((total + 1))
  if [ -n "$expected" ] && [ "$expected" == "$actual" ]; then
    echo "ok   $(basename "$f") ($(echo "$expected" | wc -l | tr -d ' ') checks)"
  else
    echo "FAIL $(basename "$f")" >&2
    echo "  expected: $(echo $expected)" >&2
    echo "  actual:   $(echo $actual)" >&2
    status=1
  fi
done
[ "$total" -gt 0 ] || { echo "FAIL: no scripts found" >&2; exit 1; }
exit "$status"
