#!/usr/bin/env bash
# Run the checks for the configuration, policy and modelling languages under lang/.
#
#   scripts/check_config_languages.sh            all languages
#   scripts/check_config_languages.sh cue pkl    only these
#
# Each language has one function, check_<language>, and needs its own tool on
# PATH (see lang/<language>/README.md and .github/workflows/config-languages.yml
# for the pinned versions). A check passes when the replay of the shared vectors
# passes, every valid-* example is accepted and every invalid-* example is rejected.
# Exit status: 0 if every selected language passed, 1 otherwise.
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LANG_DIR="$ROOT/lang"
PYTHON="${PYTHON:-python}"
FAILED=()
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

# run <what> <command...>: the command has to succeed.
run() {
  local what="$1"; shift
  if "$@" >"$OUT" 2>&1; then
    echo "  ok    $what"
  else
    echo "  FAIL  $what"
    sed 's/^/        /' "$OUT" | head -20
    return 1
  fi
}

# reject <what> <command...>: the command has to fail.
reject() {
  local what="$1"; shift
  "$@" >"$OUT" 2>&1
  local code=$?
  if [ "$code" -eq 0 ]; then
    echo "  FAIL  $what was accepted"
    return 1
  fi
  # 126 and 127 mean the tool did not run at all, which is not a rejection.
  if [ "$code" -eq 126 ] || [ "$code" -eq 127 ]; then
    echo "  FAIL  $what: command did not run"
    sed 's/^/        /' "$OUT" | head -5
    return 1
  fi
  echo "  ok    $what rejected"
}

# examples <glob-dir> <extension> <command...>: run the command with each example
# file appended. valid-* must pass, invalid-* must fail.
examples() {
  local dir="$1" ext="$2"; shift 2
  local status=0 file name
  for file in "$dir"/valid-*."$ext"; do
    name="$(basename "$file")"
    run "$name accepted" "$@" "$file" || status=1
  done
  for file in "$dir"/invalid-*."$ext"; do
    name="$(basename "$file")"
    reject "$name" "$@" "$file" || status=1
  done
  return $status
}

# ---- Smithy: smithy validate -------------------------------------------------
check_smithy() {
  cd "$LANG_DIR/smithy" || return 1
  local status=0
  run "model" smithy validate c3l.smithy || status=1
  for file in examples/valid-*.smithy; do
    run "$(basename "$file") accepted" smithy validate c3l.smithy "$file" || status=1
  done
  for file in examples/invalid-*.smithy; do
    reject "$(basename "$file")" smithy validate c3l.smithy "$file" || status=1
  done
  return $status
}

# ---- CUE: cue vet ------------------------------------------------------------
check_cue() {
  cd "$LANG_DIR/cue" || return 1
  local status=0
  run "vectors" cue vet -c c3l.cue c3l_check.cue testdata.json || status=1
  examples examples json cue vet -c -d '#Record' c3l.cue || status=1
  return $status
}

# ---- Pkl: pkl test ------------------------------------------------------------
check_pkl() {
  cd "$LANG_DIR/pkl" || return 1
  run "vectors" pkl test c3l.test.pkl
}

# ---- Rego: opa test -------------------------------------------------------------
check_rego() {
  cd "$LANG_DIR/rego" || return 1
  run "vectors" opa test --fail-on-empty .
}

# ---- LinkML: linkml-validate ------------------------------------------------------
check_linkml() {
  cd "$LANG_DIR/linkml" || return 1
  local status=0
  run "schema" linkml-validate c3l.yaml || status=1
  examples examples json linkml-validate -s c3l.yaml -C Rating || status=1
  return $status
}

# ---- TypeSpec: tsp compile, then the emitted JSON Schema -------------------------------
check_typespec() {
  cd "$LANG_DIR/typespec" || return 1
  local status=0
  run "tsp compile" npx --no-install tsp compile . --warn-as-error || status=1
  run "emitted schema and examples" "$PYTHON" check_schema.py || status=1
  return $status
}

# ---- Nickel: nickel eval ----------------------------------------------------------------
check_nickel() {
  cd "$LANG_DIR/nickel" || return 1
  run "vectors" nickel eval c3l_test.ncl
}

# ---- KCL: kcl run and kcl vet ---------------------------------------------------------------
check_kcl() {
  cd "$LANG_DIR/kcl" || return 1
  local status=0
  run "vectors" kcl run c3l.k c3l_check.k || status=1
  local file
  for file in examples/valid-*.json; do
    run "$(basename "$file") accepted" kcl vet "$file" c3l.k -s Record || status=1
  done
  for file in examples/invalid-*.json; do
    reject "$(basename "$file")" kcl vet "$file" c3l.k -s Record || status=1
  done
  return $status
}

# ---- Jsonnet: jsonnet -----------------------------------------------------------------------------
check_jsonnet() {
  cd "$LANG_DIR/jsonnet" || return 1
  run "vectors" jsonnet c3l_test.jsonnet
}

# ---- CEL: cel-go over the vectors -------------------------------------------------------------------
check_cel() {
  cd "$LANG_DIR/cel" || return 1
  run "vectors" go run .
}

# ---- Schematron: ISO Schematron through lxml -----------------------------------------------------------
check_schematron() {
  cd "$LANG_DIR/schematron" || return 1
  run "examples" "$PYTHON" validate.py
}

# ---- Frictionless: frictionless validate ------------------------------------------------------------------
check_frictionless() {
  cd "$LANG_DIR/frictionless" || return 1
  local status=0 file
  for file in examples/valid-*.csv; do
    run "$(basename "$file") accepted" frictionless validate "$file" --schema c3l.schema.json || status=1
  done
  for file in examples/invalid-*.csv; do
    reject "$(basename "$file")" frictionless validate "$file" --schema c3l.schema.json || status=1
  done
  return $status
}

ALL=(smithy cue pkl rego linkml typespec nickel kcl jsonnet cel schematron frictionless)
if [ "$#" -eq 0 ]; then
  set -- "${ALL[@]}"
fi

for language in "$@"; do
  if ! declare -F "check_$language" >/dev/null; then
    echo "unknown language: $language (one of: ${ALL[*]})"
    exit 2
  fi
  echo "== $language"
  if ! ( "check_$language" ); then
    FAILED+=("$language")
  fi
done

if [ "${#FAILED[@]}" -gt 0 ]; then
  echo "FAILED: ${FAILED[*]}"
  exit 1
fi
echo "all passed: $*"
