#!/usr/bin/env bash
# Build the Ecmarkup specification and the Typst paper.
#
#   scripts/build_ecmarkup_typst.sh OUTPUT_DIR
#
# Writes OUTPUT_DIR/ecmarkup/index.html (with OUTPUT_DIR/ecmarkup/assets) and
# OUTPUT_DIR/paper/c3l.pdf, and fails on any warning from either tool. It installs
# nothing: ecmarkup and typst have to be on PATH, or named in these variables:
#
#   ECMARKUP  command that runs ecmarkup   (default: ecmarkup)
#   TYPST     command that runs typst      (default: typst)
#
# Needs: Node.js with `npm install -g ecmarkup`, and the Typst CLI.
set -euo pipefail

if [ $# -ne 1 ]; then
  echo "usage: $0 OUTPUT_DIR" >&2
  exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$1"
ECMARKUP="${ECMARKUP:-ecmarkup}"
TYPST="${TYPST:-typst}"

mkdir -p "$out/ecmarkup" "$out/paper"
log="$(mktemp)"
trap 'rm -f "$log"' EXIT

# --- Ecmarkup. --strict turns every lint warning into an error.
# shellcheck disable=SC2086  # ECMARKUP may be a command with arguments
$ECMARKUP --strict --lint-spec \
  --assets external --assets-dir "$out/ecmarkup/assets" \
  "$root/ecmarkup/spec.emu" "$out/ecmarkup/index.html"
echo "built $out/ecmarkup/index.html"

# --- Typst. There is no warnings-as-errors flag, so any diagnostic fails the build.
# Typst warns about every font family it cannot find, so pick the first installed
# sans-serif family here and pass it in; the paper falls back to the Libertinus
# Serif that is built into Typst.
# shellcheck disable=SC2086
installed="$($TYPST fonts | tr -d '\r')"
font=""
for candidate in "Liberation Sans" "DejaVu Sans" "Arial" "Helvetica" "Noto Sans"; do
  if printf '%s\n' "$installed" | grep -qxF "$candidate"; then
    font="$candidate"
    break
  fi
done
args=()
if [ -n "$font" ]; then
  args+=(--input "font=$font")
fi
echo "paper font: ${font:-Libertinus Serif (built in)}"

# shellcheck disable=SC2086
if ! $TYPST compile "${args[@]}" "$root/paper/c3l.typ" "$out/paper/c3l.pdf" 2>"$log"; then
  cat "$log" >&2
  exit 1
fi
if [ -s "$log" ]; then
  cat "$log" >&2
  echo "typst printed warnings" >&2
  exit 1
fi
echo "built $out/paper/c3l.pdf"
