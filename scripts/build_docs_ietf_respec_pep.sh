#!/usr/bin/env bash
# Build the Internet-Draft, the ReSpec document and the PEP into one output directory.
#
#   scripts/build_docs_ietf_respec_pep.sh OUT_DIR
#
# Writes:
#   OUT_DIR/ietf/draft-wptk-c3l-00.html and .txt   (kramdown-rfc, then xml2rfc)
#   OUT_DIR/respec/index.html                      (respec, static HTML)
#   OUT_DIR/pep/index.html                         (docutils)
#
# Installs nothing. Needs kramdown-rfc, xml2rfc, respec (with a headless browser) and docutils on
# the PATH. See ietf/README.md, respec/README.md and pep/README.md. Any warning from a tool fails
# the build. xml2rfc and respec fetch from the network (RFC reference entries, the ReSpec script).
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "usage: $0 OUT_DIR" >&2
  exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$1"
out="$(cd "$1" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

mkdir -p "$out/ietf" "$out/respec" "$out/pep"

# --- Internet-Draft ------------------------------------------------------------------------
draft="draft-wptk-c3l-00"
echo "== Internet-Draft"
# Run from the work directory so that kramdown-rfc and xml2rfc leave their caches there.
(
  cd "$work"
  kramdown-rfc "$root/ietf/$draft.md" > "$draft.xml" 2> kramdown.log
  cat kramdown.log
  if grep -q '\*\*\*' kramdown.log; then
    echo "kramdown-rfc reported a problem" >&2
    exit 1
  fi
  xml2rfc --text --html --cache "$work/cache" --path "$out/ietf" "$draft.xml" > xml2rfc.log 2>&1 \
    || { cat xml2rfc.log; exit 1; }
  cat xml2rfc.log
  if grep -qiE 'warning|error' xml2rfc.log; then
    echo "xml2rfc reported a warning or error" >&2
    exit 1
  fi
)

# --- ReSpec --------------------------------------------------------------------------------
echo "== ReSpec"
# RESPEC_FLAGS carries extra options, such as --disable-sandbox on CI runners.
# shellcheck disable=SC2086
respec --haltonerror --haltonwarn -t 120 ${RESPEC_FLAGS:-} \
  --src "$root/respec/index.html" --out "$out/respec/index.html"

# --- PEP -----------------------------------------------------------------------------------
echo "== PEP"
"${PYTHON:-python3}" -m docutils --reader pep --writer html5 --strict \
  --title "C3L: The 350-Star Rating System" \
  "$root/pep/pep-c3l.rst" "$out/pep/index.html"

echo "Built into $out"
