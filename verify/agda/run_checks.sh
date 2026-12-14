#!/usr/bin/env bash
# Type-check C3L.agda. A successful check is the proof. --safe (set in the file) forbids
# postulates, unsolved holes and TERMINATING pragmas.
# Usage: verify/agda/run_checks.sh   (needs `agda`; no library is used)
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
agda --version | head -1
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp "$here/C3L.agda" "$tmp/"
( cd "$tmp" && agda --no-libraries C3L.agda )
echo "ok   C3L.agda type-checks"
