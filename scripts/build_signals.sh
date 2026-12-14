#!/usr/bin/env bash
# Regenerate every signalling-system encoding, round-trip all 350 scores through
# each decoder, and write the viewable outputs for the score 267.
#
# Usage: scripts/build_signals.sh OUT_DIR
#
# Writes OUT_DIR/signals/<item>/..., OUT_DIR/signals/index.html and
# OUT_DIR/signals/roundtrip.txt. Needs Python 3.11 or later. The barcode item
# also needs zint, zbarimg and the pip packages zxing-cpp and pillow; dmtxread,
# multimon-ng and mido are used when present, and required when REQUIRE_TOOLS=1.
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "usage: $0 OUT_DIR" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mkdir -p "$1" && cd "$1" && pwd)"
SIG="$OUT/signals"
PY="${PYTHON:-python3}"
export PYTHONPATH="$ROOT/src:$ROOT${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
cd "$ROOT"
mkdir -p "$SIG"
: > "$SIG/roundtrip.txt"

# Round-trip all 350 scores through the item's decoders, then write its outputs.
run_item() {
  local name="$1"
  "$PY" -m "signals.$name" verify | tee -a "$SIG/roundtrip.txt"
  "$PY" -m "signals.$name" emit "$SIG/$name"
}

# Optional tools: skipped with a note unless REQUIRE_TOOLS=1.
have() {
  if command -v "$1" > /dev/null 2>&1; then return 0; fi
  if [ "${REQUIRE_TOOLS:-0}" = 1 ]; then echo "required tool missing: $1" >&2; exit 1; fi
  echo "note: $1 not installed, its cross-check is skipped" >&2
  return 1
}

# ---- 1. Roman numerals ------------------------------------------------------
item_roman() { run_item roman; }

# ---- 2. Other numeral systems -----------------------------------------------
item_numerals() { run_item numerals; }

# ---- 3. Unified English Braille ---------------------------------------------
item_braille() { run_item braille; }

# ---- 4. Morse code ----------------------------------------------------------
item_morse() { run_item morse; }

# ---- 5. DTMF, with multimon-ng as the independent decoder -------------------
item_dtmf() {
  run_item dtmf
  if have multimon-ng; then
    local failed=0 s expected got n=0
    for s in 1 70 71 140 141 210 211 267 280 281 349 350; do
      "$PY" - "$s" "$SIG/dtmf/tmp.raw" <<'PYEOF'
import sys
from signals import dtmf
open(sys.argv[2], "wb").write(dtmf.raw_22050(int(sys.argv[1])))
PYEOF
      expected="$("$PY" -c "from signals import dtmf; print(dtmf.keys($s))")"
      got="$(multimon-ng -t raw -a DTMF -q "$SIG/dtmf/tmp.raw" 2> /dev/null | sed -n 's/^DTMF: //p' | tr -d '\n')"
      if [ "$got" != "$expected" ]; then
        echo "multimon-ng read '$got' for score $s, expected '$expected'" >&2
        failed=1
      fi
      n=$((n + 1))
    done
    rm -f "$SIG/dtmf/tmp.raw"
    [ "$failed" = 0 ] || exit 1
    echo "dtmf: multimon-ng read $n/$n sampled scores" | tee -a "$SIG/roundtrip.txt"
  fi
}

# ---- 6. Punched card --------------------------------------------------------
item_punchcard() { run_item punchcard; }

# ---- 7. Paper tape ----------------------------------------------------------
item_papertape() { run_item papertape; }

# ---- 8. Barcodes: zint makes them, zbarimg, zxing-cpp and dmtxread read them -
item_barcode() {
  command -v zint > /dev/null || { echo "zint is required for the barcode item" >&2; exit 1; }
  command -v zbarimg > /dev/null || { echo "zbarimg is required for the barcode item" >&2; exit 1; }
  have dmtxread || true
  run_item barcode
}

# ---- 9. Semaphore and numeral pennants --------------------------------------
item_semaphore() { run_item semaphore; }

# ---- 10. Seven-segment and dot matrix ---------------------------------------
item_sevensegment() { run_item sevensegment; }

# ---- 11. MIDI, with mido as the independent reader ---------------------------
item_midi() {
  run_item midi
  if "$PY" -c "import mido" 2> /dev/null; then
    "$PY" -m signals.midi.check_mido | tee -a "$SIG/roundtrip.txt"
  elif [ "${REQUIRE_TOOLS:-0}" = 1 ]; then
    echo "required module missing: mido" >&2
    exit 1
  else
    echo "note: mido not installed, its cross-check is skipped" >&2
  fi
}

# ---- 12. Tap code -----------------------------------------------------------
item_tapcode() { run_item tapcode; }

item_roman
item_numerals
item_braille
item_morse
item_dtmf
item_punchcard
item_papertape
item_barcode
item_semaphore
item_sevensegment
item_midi
item_tapcode

"$PY" -m signals.index "$OUT"
echo "wrote $SIG/index.html"
