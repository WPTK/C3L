#!/usr/bin/env bash
# Compile metanorma/c3l.adoc with the official Metanorma Docker image.
#
# Usage: scripts/build_metanorma.sh OUTPUT_DIR
#
# Writes OUTPUT_DIR/metanorma/index.html. The generic flavour has no PDF output.
# Prints Metanorma's log and exits non-zero if Metanorma reports errors.
set -euo pipefail

out="${1:?usage: $0 OUTPUT_DIR}"
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$repo/metanorma"
log="$(mktemp)"
trap 'rm -f "$log"' EXIT

# ---- The one place that knows how to run Metanorma. Correct it here. ----
run_metanorma() {
  docker run --rm \
    -v "$src:/metanorma" -w /metanorma \
    metanorma/metanorma \
    metanorma compile -t generic -x html c3l.adoc
}
# --------------------------------------------------------------------------

status=0
run_metanorma 2>&1 | tee "$log" || status=$?

mkdir -p "$out/metanorma"
[ -f "$src/c3l.html" ] && cp "$src/c3l.html" "$out/metanorma/index.html"
# Metanorma writes validation problems to c3l.err.html and c3l.err.
for report in "$src/c3l.err" "$src/c3l.err.html"; do
  if [ -f "$report" ]; then
    echo "--- $(basename "$report") ---"
    cat "$report"
  fi
done

if [ "$status" -ne 0 ]; then
  echo "metanorma exited with status $status" >&2
  exit "$status"
fi
if grep -Eqi '\b(error|fatal)\b' "$log"; then
  echo "metanorma reported errors (see log above)" >&2
  exit 1
fi
if [ ! -f "$out/metanorma/index.html" ]; then
  echo "no HTML output was produced" >&2
  exit 1
fi
# The generic flavour ships placeholder branding. None of it may reach the site.
if grep -Eqi 'Acme|ribose\.com|All rights reserved' "$out/metanorma/index.html"; then
  echo "placeholder branding found in the output; check metanorma.yml and :customize:" >&2
  exit 1
fi
echo "built $out/metanorma/index.html"
