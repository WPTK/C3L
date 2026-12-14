#!/usr/bin/env bash
# Validate and build the publishing formats under pub/.
#
#   scripts/build_publishing_formats.sh OUT_DIR [FORMAT ...]
#
# FORMAT is one of: asciidoc epub jats akn srfi sphinx org eip groff-ms sgml. With none given,
# all ten are built. Each format writes into OUT_DIR/<format>/: an index.html where the format
# renders to HTML, and the .epub, PDF, text or XML file where it does not. Any warning or error
# from a tool fails the build. See pub/README.md for the tools and the versions the workflow uses.
#
# Needs on the PATH, for the formats built: asciidoctor, java and curl (epub, srfi), xmllint
# (jats, akn), chibi-scheme (srfi), sphinx-build (sphinx), emacs and python3 (org), eipw (eip),
# groff (groff-ms), onsgmls (sgml). Downloads go to OUT_DIR/.tools and are checked against a
# SHA-256 that is pinned here or in pub/*/*.sha256.
#
# Build dates: a few formats require a date (the EPUB modification time, the Akoma Ntoso FRBR dates
# and the EIP "created" header). None is stored in the repository. They are taken from
# SOURCE_DATE_EPOCH when set and from the clock otherwise, when the build runs.
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "usage: $0 OUT_DIR [FORMAT ...]" >&2
  exit 2
fi

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$1"
out="$(cd "$1" && pwd)"
shift
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
tools="$out/.tools"
mkdir -p "$tools"

EPUBCHECK_VERSION="5.4.0"
EPUBCHECK_SHA256="33350c61038e71dfb3d45a76aed04bf5481e6d5500cb780f6e98db8bbd15a28c"
VNU_VERSION="26.12.12"
VNU_SHA256="8606142813c74d6ddd2e3449cb5eec9842e7a5c21caaff317145a720a73a08ef"
JATS_BASE_URL="https://jats.nlm.nih.gov/archiving/1.3"
AKN_BASE_URL="https://docs.oasis-open.org/legaldocml/akn-core/v1.0/os/part2-specs/schemas"

# --- helpers ----------------------------------------------------------------------------------

build_date() {
  if [ -n "${SOURCE_DATE_EPOCH:-}" ]; then
    date -u -d "@$SOURCE_DATE_EPOCH" +%Y-%m-%d
  else
    date -u +%Y-%m-%d
  fi
}

# fetch URL SHA256 DEST: download once, verify always.
fetch() {
  local url="$1" sha="$2" dest="$3"
  if [ ! -f "$dest" ]; then
    curl -fsSL --retry 3 -o "$dest" "$url"
  fi
  echo "$sha  $dest" | sha256sum -c - >/dev/null
}

# A tool's output has to be empty: a warning on stderr is a failure even when the exit status is 0.
must_be_silent() {
  local label="$1" file="$2"
  if [ -s "$file" ]; then
    echo "$label printed warnings:" >&2
    cat "$file" >&2
    return 1
  fi
}

epubcheck_jar() {
  if [ -n "${EPUBCHECK_JAR:-}" ]; then
    echo "$EPUBCHECK_JAR"
    return
  fi
  local dir="$tools/epubcheck-$EPUBCHECK_VERSION"
  if [ ! -f "$dir/epubcheck.jar" ]; then
    fetch "https://github.com/w3c/epubcheck/releases/download/v$EPUBCHECK_VERSION/epubcheck-$EPUBCHECK_VERSION.zip" \
      "$EPUBCHECK_SHA256" "$tools/epubcheck.zip"
    unzip -q -o "$tools/epubcheck.zip" -d "$tools"
  fi
  echo "$dir/epubcheck.jar"
}

vnu_jar() {
  if [ -n "${VNU_JAR:-}" ]; then
    echo "$VNU_JAR"
    return
  fi
  local dir="$tools/vnu-jar-$VNU_VERSION"
  if [ ! -f "$dir/package/build/dist/vnu.jar" ]; then
    mkdir -p "$dir"
    fetch "https://registry.npmjs.org/vnu-jar/-/vnu-jar-$VNU_VERSION.tgz" "$VNU_SHA256" "$tools/vnu-jar.tgz"
    tar -xzf "$tools/vnu-jar.tgz" -C "$dir"
  fi
  echo "$dir/package/build/dist/vnu.jar"
}

# --- one function per format ------------------------------------------------------------------

# AsciiDoc: Asciidoctor to HTML5. Any warning fails.
build_asciidoc() {
  mkdir -p "$out/asciidoc"
  asciidoctor --failure-level=WARN -b html5 -o "$out/asciidoc/index.html" "$root/pub/asciidoc/c3l.adoc"
}

# EPUB 3: assemble with the standard-library script, then EPUBCheck with warnings as failures.
build_epub() {
  mkdir -p "$out/epub"
  python3 "$root/pub/epub/build_epub.py" "$out/epub/c3l.epub"
  java -jar "$(epubcheck_jar)" --failonwarnings "$out/epub/c3l.epub"
}

# JATS 1.3: fetch the pinned archiving DTD, validate against it with xmllint.
build_jats() {
  local dtd="$tools/jats-dtd-1.3"
  python3 "$root/scripts/fetch_pinned.py" "$JATS_BASE_URL" "$root/pub/jats/dtd.sha256" "$dtd"
  # The DOCTYPE names the DTD relative to the document, so validate a copy next to the DTD.
  local stage="$work/jats"
  mkdir -p "$stage" "$out/jats"
  cp -r "$dtd/." "$stage/"
  cp "$root/pub/jats/c3l.xml" "$stage/c3l.xml"
  xmllint --noout --valid "$stage/c3l.xml"
  cp "$root/pub/jats/c3l.xml" "$out/jats/c3l.xml"
}

# Akoma Ntoso 3.0: fetch the pinned OASIS schema, fill in the build date, validate against the XSD.
build_akn() {
  local xsd="$tools/akn-xsd-3.0"
  python3 "$root/scripts/fetch_pinned.py" "$AKN_BASE_URL" "$root/pub/akn/xsd.sha256" "$xsd"
  mkdir -p "$out/akn"
  sed "s/@BUILD_DATE@/$(build_date)/g" "$root/pub/akn/c3l-act.xml" > "$out/akn/c3l-act.xml"
  xmllint --noout --schema "$xsd/akomantoso30.xsd" "$out/akn/c3l-act.xml"
}

# SRFI-style: the Scheme sample runs against the vectors under chibi-scheme, the page passes vnu.
build_srfi() {
  mkdir -p "$out/srfi"
  python3 "$root/pub/srfi/generate_scheme_vectors.py" --check
  (cd "$root" && chibi-scheme -I pub/srfi pub/srfi/test-c3l.scm pub/srfi/c3l-vectors.scm)
  java -jar "$(vnu_jar)" "$root/pub/srfi/srfi-style-c3l.html" > "$work/vnu.txt" 2>&1 || true
  must_be_silent "the Nu HTML Checker" "$work/vnu.txt"
  cp "$root/pub/srfi/srfi-style-c3l.html" "$out/srfi/index.html"
  cp "$root/pub/srfi/c3l.sld" "$root/pub/srfi/test-c3l.scm" "$root/pub/srfi/c3l-vectors.scm" "$out/srfi/"
}

# Sphinx: -W turns warnings into errors; the doctest builder runs the worked examples.
build_sphinx() {
  mkdir -p "$out/sphinx"
  sphinx-build -W --keep-going -q -b html -d "$work/doctrees-html" "$root/pub/sphinx" "$out/sphinx"
  sphinx-build -W --keep-going -q -b doctest -d "$work/doctrees-doctest" "$root/pub/sphinx" "$work/doctest"
  grep -q "0 failures in tests" "$work/doctest/output.txt"
  grep -q "0 failures in setup code" "$work/doctest/output.txt"
}

# Org: Emacs in batch mode exports to HTML and runs the Babel blocks. A Python error fails.
build_org() {
  mkdir -p "$out/org" "$work/org"
  cp "$root/pub/org/c3l.org" "$work/org/c3l.org"
  (
    cd "$work/org"
    emacs --batch -Q \
      --eval "(require 'org)" \
      --eval "(setq org-confirm-babel-evaluate nil org-babel-python-command \"python3\" org-html-htmlize-output-type nil)" \
      --eval "(org-babel-do-load-languages 'org-babel-load-languages '((python . t)))" \
      --visit c3l.org -f org-html-export-to-html > export.log 2>&1 || { cat export.log; exit 1; }
    if grep -Eiq 'traceback|error|exited with code' export.log || grep -q 'Traceback' c3l.html; then
      cat export.log
      echo "the Org export reported an error" >&2
      exit 1
    fi
  )
  cp "$work/org/c3l.html" "$out/org/index.html"
}

# EIP-style: eipw with the two rules that cannot apply to an out-of-repository document:
#   markdown-spell      the project's own words (C3L, WPTK, IMDb, ...) are not in the dictionary
#   markdown-copyright  an EIP must end with a CC0 waiver; this document keeps its MIT notice
build_eip() {
  mkdir -p "$out/eip" "$work/eip"
  sed "s/@BUILD_DATE@/$(build_date)/g" "$root/pub/eip/eip-0.md" > "$work/eip/eip-0.md"
  eipw -A markdown-spell -A markdown-copyright "$work/eip/eip-0.md"
  cp "$work/eip/eip-0.md" "$out/eip/eip-0.md"
}

# groff ms: -ww makes every warning visible; the build fails if there is any output on stderr.
# tbl (-t) is needed for the tables.
build_groff_ms() {
  mkdir -p "$out/groff-ms"
  (
    cd "$root/pub/groff-ms"
    groff -t -ms -ww -Tpdf c3l.ms > "$out/groff-ms/c3l.pdf" 2> "$work/groff-pdf.err"
    groff -t -ms -ww -Tutf8 -P-cbou c3l.ms > "$out/groff-ms/c3l.txt" 2> "$work/groff-txt.err"
  )
  must_be_silent "groff (pdf)" "$work/groff-pdf.err"
  must_be_silent "groff (utf8)" "$work/groff-txt.err"
}

# SGML: validate with OpenSP against the DTD and the SGML declaration.
build_sgml() {
  mkdir -p "$out/sgml"
  (cd "$root/pub/sgml" && onsgmls -s c3l.decl c3l.sgm)
  cp "$root/pub/sgml/c3l.decl" "$root/pub/sgml/c3l.dtd" "$root/pub/sgml/c3l.sgm" "$out/sgml/"
}

# --- main -------------------------------------------------------------------------------------

all="asciidoc epub jats akn srfi sphinx org eip groff-ms sgml"
formats="${*:-$all}"
for f in $formats; do
  case " $all " in
    *" $f "*) ;;
    *) echo "unknown format: $f (one of: $all)" >&2; exit 2 ;;
  esac
done
for f in $formats; do
  echo "== $f"
  "build_${f//-/_}"
done
echo "built: $formats"
