#!/usr/bin/env bash
# Build and test the classic implementations under classic/.
#
# Usage: scripts/test_impl_classic.sh <language>...     language is one of the names below, or "all"
#
# Each language has one function, test_<language>. Each one builds the implementation into a
# build directory that git ignores, replays the shared vectors, prints "<n> vectors replayed",
# and exits non-zero on any mismatch. The tools come from the Ubuntu package of the same name
# (Nix from its official installer); .github/workflows/impl-classic.yml installs them.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLASSIC="$ROOT/classic"
VECTORS="$CLASSIC/_vectors"

# --- Ada: GNAT and gprbuild -------------------------------------------------------------------
test_ada() {
  cd "$CLASSIC/ada"
  gnat --version | head -1
  gprbuild --version | head -1
  gprbuild -q -P c3l.gpr
  ./_build/vectors "$VECTORS"
}

# --- Pascal: Free Pascal ----------------------------------------------------------------------
test_pascal() {
  cd "$CLASSIC/pascal"
  fpc -iV
  mkdir -p _build
  fpc -Mobjfpc -Sh -Fu. -FU_build -FE_build -ovectors vectors.pas
  ./_build/vectors "$VECTORS"
}

# --- ALGOL 68: Algol 68 Genie -----------------------------------------------------------------
test_algol68() {
  cd "$CLASSIC/algol68"
  mkdir -p _build
  a68g --version | head -1
  # a68g exits 0 after "stop", so the verdict is read from the summary line.
  a68g vectors.a68 -- "$VECTORS" 2> /dev/null | tee _build/out.txt
  grep -q ' vectors replayed, 0 failed,' _build/out.txt
}

# --- REXX: Regina -----------------------------------------------------------------------------
test_rexx() {
  cd "$CLASSIC/rexx"
  rexx -v | head -1
  rexx vectors.rexx "$VECTORS"
}

# --- Erlang: erlc and escript -----------------------------------------------------------------
test_erlang() {
  cd "$CLASSIC/erlang"
  erl -noshell -eval 'io:format("Erlang/OTP ~s~n", [erlang:system_info(otp_release)]), halt().'
  mkdir -p _build
  erlc -Wall -o _build c3l.erl
  escript vectors.escript _build "$VECTORS"
}

# --- Elixir: plain script ---------------------------------------------------------------------
test_elixir() {
  cd "$CLASSIC/elixir"
  elixir --version | tail -1
  elixir vectors.exs "$VECTORS"
}

# --- jq: reads vectors/c3l-vectors.json directly ----------------------------------------------
test_jq() {
  cd "$ROOT"
  jq --version
  jq -n -r -e -L classic/jq --slurpfile v vectors/c3l-vectors.json -f classic/jq/test.jq
}

# --- WebAssembly text: wat2wasm and spectest-interp -------------------------------------------
test_wat() {
  cd "$CLASSIC/wat"
  wat2wasm --version
  mkdir -p _build
  wat2wasm c3l.wat -o _build/c3l.wasm
  wasm-validate _build/c3l.wasm
  python3 gen_wast.py _build/c3l.wasm "$VECTORS" _build/c3l.wast
  wast2json _build/c3l.wast -o _build/c3l.json
  spectest-interp _build/c3l.json
}

# --- VHDL: GHDL -------------------------------------------------------------------------------
test_vhdl() {
  cd "$CLASSIC/vhdl"
  ghdl --version | head -1
  mkdir -p _build
  ghdl -a --std=08 --workdir=_build c3l.vhd c3l_tb.vhd
  ghdl -e --std=08 --workdir=_build c3l_tb
  ghdl -r --std=08 --workdir=_build c3l_tb > _build/dump.txt
  tail -1 _build/dump.txt
  python3 ../hw_check.py _build/dump.txt "$VECTORS"
}

# --- Verilog: Icarus Verilog ------------------------------------------------------------------
test_verilog() {
  cd "$CLASSIC/verilog"
  iverilog -V | head -1
  mkdir -p _build
  iverilog -g2012 -Wall -o _build/c3l_tb c3l.v c3l_tb.v
  vvp -n _build/c3l_tb > _build/dump.txt
  grep -v '^DUMP' _build/dump.txt
  python3 ../hw_check.py _build/dump.txt "$VECTORS"
}

# --- NASM: x86-64 System V, with a C driver ---------------------------------------------------
test_nasm() {
  cd "$CLASSIC/nasm"
  nasm -v
  mkdir -p _build
  nasm -f elf64 -Wall -o _build/c3l.o c3l.asm
  gcc -O1 -Wall -Wextra -o _build/vectors driver.c _build/c3l.o
  ./_build/vectors "$VECTORS"
}

# --- Nix: nix-instantiate ---------------------------------------------------------------------
test_nix() {
  cd "$ROOT"
  nix-instantiate --version
  nix-instantiate --eval --strict --json classic/nix/test.nix
}

languages=(ada pascal algol68 rexx erlang elixir jq wat vhdl verilog nasm nix)

main() {
  if [ "$#" -eq 0 ]; then
    echo "usage: $0 <language>... | all" >&2
    echo "languages: ${languages[*]}" >&2
    exit 2
  fi
  if [ "$1" = "all" ]; then
    set -- "${languages[@]}"
  fi
  local status=0 lang
  for lang in "$@"; do
    if ! declare -F "test_$lang" > /dev/null; then
      echo "unknown language: $lang" >&2
      exit 2
    fi
    echo "== $lang =="
    if ! ( "test_$lang" ); then
      echo "FAILED: $lang" >&2
      status=1
    fi
  done
  exit "$status"
}

main "$@"
