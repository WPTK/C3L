#!/usr/bin/env bash
# Regenerate and check the media items, and write the viewable outputs.
#
# Usage: scripts/build_media.sh OUT_DIR [ITEM ...]
#
# ITEM is one of: table fsm html-css chart qr music openscad units font esolang
# (all of them when none is named). Outputs go to OUT_DIR/media/<item>/.
# Each item first checks that its committed generated files are current (it
# never rewrites them), then runs its real-tool check and writes its outputs.
# Needs the tools named in media/README.md. Set PYTHON to choose the interpreter
# (default python3).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PYTHON:-python3}"
OUT="${1:?usage: build_media.sh OUT_DIR [ITEM ...]}"
shift || true
OUT="$(mkdir -p "$OUT" && cd "$OUT" && pwd)"

cd "$ROOT"

# Fail if a committed generated file differs from what its generator writes.
check_generated() {
  "$PY" "media/$1/generate.py" --check
}

item_table() {
  local out="$OUT/media/table"; mkdir -p "$out"
  check_generated table
  "$PY" media/table/check.py python
  grep --version | head -n 1
  "$PY" media/table/check.py grep
  node --version
  "$PY" media/table/check.py node
  cp media/table/c3l-table.csv media/table/c3l-regex.txt "$out/"
}

item_fsm() {
  local out="$OUT/media/fsm"; mkdir -p "$out"
  check_generated fsm
  "$PY" media/fsm/walk.py --exhaustive
  dot -V
  dot -Tsvg media/fsm/c3l-parser.dot -o "$out/c3l-parser.svg"
  grep -q '<svg' "$out/c3l-parser.svg"
  cp media/fsm/c3l-parser.dot "$out/"
}

item_html_css() {
  local out="$OUT/media/html-css"; mkdir -p "$out"
  check_generated html-css
  "$PY" media/html-css/check.py --all
  cp media/html-css/index.html "$out/"
}

item_chart() {
  local out="$OUT/media/chart"; mkdir -p "$out"
  check_generated chart
  "$PY" media/chart/check.py
  rsvg-convert --version
  rsvg-convert -f pdf -o "$out/c3l-chart.pdf" media/chart/c3l-chart.svg
  pdfinfo "$out/c3l-chart.pdf" | tee "$out/pdfinfo.txt"
  grep -q '^Pages: *1$' "$out/pdfinfo.txt"
  rm "$out/pdfinfo.txt"
  cp media/chart/c3l-chart.svg "$out/"
}

item_qr() {
  local out="$OUT/media/qr"; mkdir -p "$out"
  check_generated qr
  qrencode --version 2>&1 | head -n 1
  "$PY" media/qr/check.py --all
  "$PY" media/qr/generate.py --png "$out"
  local f
  for f in "$out"/c3l-*.png; do
    zbarimg --quiet --raw "$f"
  done
}

item_music() {
  local out="$OUT/media/music"; mkdir -p "$out"
  check_generated music
  "$PY" media/music/generate.py --example --check
  lilypond --version | head -n 1
  "$PY" media/music/check.py --out "$out"
}

item_openscad() {
  local out="$OUT/media/openscad"; mkdir -p "$out"
  check_generated openscad
  openscad --version
  "$PY" media/openscad/check.py --out "$out"
  cp media/openscad/slider.scad "$out/"
}

item_units() {
  local out="$OUT/media/units"; mkdir -p "$out"
  check_generated units
  units --version | head -n 1
  "$PY" media/units/check.py
  cp media/units/c3l.units "$out/"
}

item_font() {
  local out="$OUT/media/font"; mkdir -p "$out"
  "$PY" media/font/build.py "$out/c3l-stars.ttf"
  hb-shape --version | head -n 1
  "$PY" media/font/check.py "$out/c3l-stars.ttf"
  "$PY" media/font/specimen.py "$out/specimen.html"
}

item_esolang() {
  local out="$OUT/media/esolang"; mkdir -p "$out"
  check_generated esolang
  "$PY" media/esolang/check.py brainfuck
  "$PY" media/esolang/check.py intercal
  "$PY" media/esolang/check.py shakespeare
  cp media/esolang/band.bf media/esolang/band.spl media/esolang/band.i "$out/"
}

ITEMS=("$@")
if [ "${#ITEMS[@]}" -eq 0 ]; then
  ITEMS=(table fsm html-css chart qr music openscad units font esolang)
fi
for item in "${ITEMS[@]}"; do
  echo "== $item =="
  "item_${item//-/_}"
done
echo "outputs are in $OUT/media"
