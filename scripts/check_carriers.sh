#!/usr/bin/env bash
# Run every check under carriers/. Usage: scripts/check_carriers.sh OUT_DIR [protocol|procedure|machine|all]
#
# Viewable outputs (SVGs, the tagged PNG and PDF files, tagged audio, the .sb3) go to OUT_DIR/carriers/.
# The tools it needs are installed by .github/workflows/carriers.yml; see the README of each item.
# Each check prints one line and the script exits 1 if any check failed (every check still runs).
set -u

if [ $# -lt 1 ]; then
    echo "usage: $0 OUT_DIR [protocol|procedure|machine|all]" >&2
    exit 2
fi
OUT_DIR=$1
GROUP=${2:-all}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PY=${PYTHON:-python}
FAILED=()
mkdir -p "$OUT_DIR/carriers"

# run NAME COMMAND...  runs one check and records a failure without stopping the others.
run() {
    local name=$1
    shift
    echo "== $name"
    if ! "$@"; then
        echo "FAILED: $name"
        FAILED+=("$name")
    fi
}

# ---------------------------------------------------------------- group A: carriers/protocol

check_http_header() { run "A1 http header (http-sfv)" "$PY" "$ROOT/carriers/protocol/http-header/check.py"; }
check_media_type()  { run "A2 media type (jsonschema)" "$PY" "$ROOT/carriers/protocol/media-type/check.py"; }
check_uri_scheme()  { run "A3 c3l: URI scheme" "$PY" "$ROOT/carriers/protocol/uri-scheme/check.py"; }
check_dns_txt()     { run "A4 DNS TXT (dnspython)" "$PY" "$ROOT/carriers/protocol/dns-txt/check.py"; }
check_html()        { run "A5 HTML (extruct)" "$PY" "$ROOT/carriers/protocol/html/check.py"; }
check_feed()        { run "A6 feeds (xmllint, jing)" "$PY" "$ROOT/carriers/protocol/feed/check.py"; }
check_xmp()         { run "A7 XMP (exiftool)" "$PY" "$ROOT/carriers/protocol/xmp/check.py" "$OUT_DIR"; }
check_audio()       { run "A8 audio tags (mutagen)" "$PY" "$ROOT/carriers/protocol/audio/check.py" "$OUT_DIR"; }
check_calendar()    { run "A9 calendar and contacts (icalendar, vobject)" "$PY" "$ROOT/carriers/protocol/calendar/check.py"; }
check_git()         { run "A10 git trailer and notes" "$PY" "$ROOT/carriers/protocol/git/check.py"; }

group_protocol() {
    check_http_header
    check_media_type
    check_uri_scheme
    check_dns_txt
    check_html
    check_feed
    check_xmp
    check_audio
    check_calendar
    check_git
}

# ---------------------------------------------------------------- group B: carriers/procedure

check_dice()        { run "B11 dice" "$PY" "$ROOT/carriers/procedure/dice/check.py"; }
check_cards()       { run "B12 playing cards" "$PY" "$ROOT/carriers/procedure/cards/check.py"; }
check_slide_rule()  { run "B13 slide rule" "$PY" "$ROOT/carriers/procedure/slide-rule/check.py" "$OUT_DIR"; }
check_volvelle()    { run "B14 volvelle" "$PY" "$ROOT/carriers/procedure/volvelle/check.py" "$OUT_DIR"; }

group_procedure() {
    check_dice
    check_cards
    check_slide_rule
    check_volvelle
}

# ---------------------------------------------------------------- group C: carriers/machine

check_turing()      { run "C15 Turing machine" "$PY" "$ROOT/carriers/machine/turing/check.py"; }
check_lambda()      { run "C16 lambda calculus" "$PY" "$ROOT/carriers/machine/lambda/check.py"; }
check_counter()     { run "C17 counter machine" "$PY" "$ROOT/carriers/machine/counter/check.py"; }
# C18 (cellular automaton or tag system) was not added; see carriers/README.md.
check_scratch()     { run "C19 Scratch (scratch-vm)" "$PY" "$ROOT/carriers/machine/scratch/check.py" "$OUT_DIR"; }

group_machine() {
    check_turing
    check_lambda
    check_counter
    check_scratch
}

case "$GROUP" in
    protocol)  group_protocol ;;
    procedure) group_procedure ;;
    machine)   group_machine ;;
    all)       group_protocol; group_procedure; group_machine ;;
    *) echo "unknown group: $GROUP" >&2; exit 2 ;;
esac

if [ ${#FAILED[@]} -gt 0 ]; then
    echo
    echo "${#FAILED[@]} check(s) failed:"
    printf '  %s\n' "${FAILED[@]}"
    exit 1
fi
echo
echo "all carrier checks passed ($GROUP)"
