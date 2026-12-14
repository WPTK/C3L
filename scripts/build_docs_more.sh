#!/usr/bin/env bash
# Validate the DocBook, DITA, TEI, man page, Texinfo and Gherkin versions of the C3L specification
# and render the first five to HTML.
#
#   scripts/build_docs_more.sh OUT_DIR
#
# Writes (each directory has an index.html):
#   OUT_DIR/docbook/   DocBook 5.1 article -> XHTML5 (DocBook XSL, xsltproc)
#   OUT_DIR/dita/      DITA 1.3 map -> HTML5 (DITA Open Toolkit)
#   OUT_DIR/tei/       TEI P5 document -> HTML5 (TEI Stylesheets, Saxon-HE)
#   OUT_DIR/man/       c3l.7 and c3l.5 -> HTML (mandoc)
#   OUT_DIR/texinfo/   Texinfo manual -> one HTML file and one Info file (makeinfo)
# and runs the Gherkin features with behave. Any warning from a tool fails the build.
#
# Installs nothing. Needs xsltproc, xmllint (libxml2-utils), jing, mandoc, makeinfo and behave on
# the PATH, plus the following, each given by an environment variable (docs/*/README.md say where
# to get them; .github/workflows/docs-more.yml shows one way):
#
#   DOCBOOK_RNG   docbook.rng of DocBook 5.1
#   DOCBOOK_XSL   the docbook-xsl-ns directory (default /usr/share/xml/docbook/stylesheet/docbook-xsl-ns)
#   DITA_OT       the DITA Open Toolkit directory (needs Java)
#   TEI_RNG       tei_all.rng
#   TEI_XSL       the TEI Stylesheets directory that holds profiles/default/html5/to.xsl
#   SAXON_CP      a class path with Saxon-HE and xmlresolver (needs Java)
#
# Optional: JING (default "jing"), BEHAVE (default "python3 -m behave").
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "usage: $0 OUT_DIR" >&2
  exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$1"
out="$(cd "$1" && pwd)"

jing="${JING:-jing}"
behave="${BEHAVE:-python3 -m behave}"
docbook_xsl="${DOCBOOK_XSL:-/usr/share/xml/docbook/stylesheet/docbook-xsl-ns}"
for name in DOCBOOK_RNG DITA_OT TEI_RNG TEI_XSL SAXON_CP; do
  if [ -z "${!name:-}" ]; then
    echo "$name is not set; see the header of $0" >&2
    exit 2
  fi
done

# Run a command that is expected to print nothing on stderr; a warning fails the build.
quiet() {
  local log
  log="$(mktemp)"
  "$@" 2> "$log" || { cat "$log" >&2; rm -f "$log"; return 1; }
  if [ -s "$log" ]; then
    cat "$log" >&2
    rm -f "$log"
    return 1
  fi
  rm -f "$log"
}

cd "$root"
rm -rf "$out/docbook" "$out/dita" "$out/tei" "$out/man" "$out/texinfo"
mkdir -p "$out/docbook" "$out/dita" "$out/tei" "$out/man" "$out/texinfo"

# --- DocBook ----------------------------------------------------------------------------------
echo "== DocBook"
$jing "$DOCBOOK_RNG" docs/docbook/c3l.xml
xmllint --noout docs/docbook/c3l.xml
xsltproc -o "$out/docbook/index.html" "$docbook_xsl/xhtml5/docbook.xsl" docs/docbook/c3l.xml
test -s "$out/docbook/index.html"

# --- DITA -------------------------------------------------------------------------------------
echo "== DITA"
# The RELAX NG schemas of DITA 1.3 validate the documents without their DOCTYPE line. (xmllint
# --valid against the DTDs works too, but libxml2 2.9.14 as patched on current Ubuntu refuses the
# DITA DTDs as an entity amplification.)
rng="$DITA_OT/plugins/org.oasis-open.dita.v1_3/rng/technicalContent/rng"
dita_tmp="$(mktemp -d)"
for file in docs/dita/topics/*.dita docs/dita/c3l.ditamap; do
  kind="$(grep -o -m1 '^<!DOCTYPE [a-z]*' "$file" | cut -d' ' -f2)"
  sed '/^<!DOCTYPE /d' "$file" > "$dita_tmp/$(basename "$file")"
  $jing "$rng/$kind.rng" "$dita_tmp/$(basename "$file")"
done
rm -rf "$dita_tmp"
"$DITA_OT/bin/dita" --input docs/dita/c3l.ditamap --format html5 --output "$out/dita" \
  --processing-mode=strict
test -s "$out/dita/index.html"

# --- TEI --------------------------------------------------------------------------------------
echo "== TEI"
$jing "$TEI_RNG" docs/tei/c3l.xml
java -cp "$SAXON_CP" net.sf.saxon.Transform -s:docs/tei/c3l.xml \
  -xsl:"$TEI_XSL/profiles/default/html5/to.xsl" -o:"$out/tei/index.html"
test -s "$out/tei/index.html"

# --- Manual pages -----------------------------------------------------------------------------
echo "== man pages"
quiet mandoc -T lint -W warning docs/man/c3l.7 docs/man/c3l.5
mandoc -T html docs/man/c3l.7 > "$out/man/c3l.7.html"
mandoc -T html docs/man/c3l.5 > "$out/man/c3l.5.html"
cat > "$out/man/index.html" <<'HTML'
<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>C3L manual pages</title></head>
<body>
<h1>C3L manual pages</h1>
<ul>
<li><a href="c3l.7.html">c3l(7)</a>, the standard</li>
<li><a href="c3l.5.html">c3l(5)</a>, the 267/350 file format</li>
</ul>
</body>
</html>
HTML

# --- Texinfo ----------------------------------------------------------------------------------
echo "== Texinfo"
(
  cd docs/texinfo
  quiet makeinfo --error-limit=0 --no-split --html -o "$out/texinfo/index.html" c3l.texi
  quiet makeinfo --error-limit=0 --no-split --info -o "$out/texinfo/c3l.info" c3l.texi
)
test -s "$out/texinfo/index.html"

# --- Gherkin ----------------------------------------------------------------------------------
echo "== Gherkin"
$behave --format progress docs/gherkin

echo "All documents validated; HTML is in $out"