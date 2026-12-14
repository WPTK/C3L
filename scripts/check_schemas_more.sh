#!/usr/bin/env bash
# Validate every schema under schemas/ and its examples with the real tools.
# Every valid-* example must pass and every invalid-* example must fail.
#
# Tools: python3 with asn1tools lxml fastavro jsonschema openapi-spec-validator
# graphql-core pyyaml yangson pyang grpcio-tools; jing, trang, xmllint, buf,
# java, node and npm. Override the commands with JING, TRANG, BUF, XMLLINT,
# AVRO_TOOLS (a jar path), PYTHON. See schemas/README or the workflow for setup.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

PYTHON="${PYTHON:-python3}"
JING="${JING:-jing}"
TRANG="${TRANG:-trang}"
BUF="${BUF:-buf}"
XMLLINT="${XMLLINT:-xmllint}"
PYANG="${PYANG:-pyang}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
failed=0

fail() { echo "FAIL  $*"; failed=1; }
pass() { echo "ok    $*"; }

# must_accept <label> <command...>: the command has to succeed
must_accept() { local label="$1"; shift; if "$@" >/dev/null 2>"$work/err"; then pass "$label"; else fail "$label"; cat "$work/err"; fi; }
# must_reject <label> <command...>: the command has to fail
must_reject() { local label="$1"; shift; if "$@" >/dev/null 2>&1; then fail "$label (accepted)"; else pass "$label"; fi; }
# by_name <label> <tool-command...> <file>: valid-* accepted, invalid-* rejected
by_name() {
  local label="$1"; shift
  local file="${!#}"
  case "$(basename "$file")" in
    valid-*) must_accept "$label $(basename "$file")" "$@" ;;
    invalid-*) must_reject "$label $(basename "$file")" "$@" ;;
    *) fail "$label: unexpected example name $file" ;;
  esac
}

echo "== YANG (pyang --strict --lint)"
must_accept "yang module" $PYANG --strict --lint schemas/yang/c3l-rating.yang

echo "== Protocol Buffers (protoc, buf lint, buf build)"
must_accept "protoc compile" "$PYTHON" -m grpc_tools.protoc -Ischemas/protobuf --descriptor_set_out="$work/c3l.pb" schemas/protobuf/c3l/v1/c3l.proto
must_accept "buf lint" $BUF lint schemas/protobuf
must_accept "buf build" $BUF build schemas/protobuf -o "$work/c3l.binpb"

echo "== XSD 1.0 (xmllint --schema)"
for f in schemas/xsd/examples/*.xml; do
  by_name "xsd xmllint" $XMLLINT --noout --schema schemas/xsd/c3l.xsd "$f"
done

echo "== RELAX NG (jing, trang)"
for f in schemas/relaxng/examples/*.xml; do
  case "$(basename "$f")" in
    # Valid for the grammar; the Schematron rules (python step) reject them.
    invalid-band-mismatch.xml|invalid-serialized-mismatch.xml) must_accept "rng grammar alone accepts $(basename "$f")" $JING schemas/relaxng/c3l.rng "$f" ;;
    *) by_name "rng jing" $JING schemas/relaxng/c3l.rng "$f" ;;
  esac
done
for f in schemas/relaxng/examples/*.xml; do
  case "$(basename "$f")" in
    invalid-band-mismatch.xml|invalid-serialized-mismatch.xml) ;;
    *) by_name "rnc jing -c" $JING -c schemas/relaxng/c3l.rnc "$f" ;;
  esac
done
must_accept "trang rnc to rng" $TRANG schemas/relaxng/c3l.rnc "$work/c3l.rng"
if diff -u schemas/relaxng/c3l.rng "$work/c3l.rng" >"$work/diff"; then
  pass "c3l.rng is the trang conversion of c3l.rnc"
else
  fail "c3l.rng differs from trang output for c3l.rnc"; cat "$work/diff"
fi
must_accept "trang rng back to rnc" $TRANG schemas/relaxng/c3l.rng "$work/back.rnc"

echo "== Avro (avro-tools idl2schemata)"
mkdir -p "$work/idl"
if [ -n "${AVRO_TOOLS:-}" ]; then
  must_accept "avro idl compiles" java -jar "$AVRO_TOOLS" idl2schemata schemas/avro/c3l.avdl "$work/idl"
else
  fail "AVRO_TOOLS is not set"
fi

echo "== OpenAPI 3.1 (redocly lint)"
if [ -n "${SKIP_REDOCLY:-}" ]; then
  echo "skip  redocly (SKIP_REDOCLY set)"
else
  npm install --silent --no-audit --no-fund --prefix "$work/redocly" @redocly/cli >/dev/null 2>&1 || fail "npm install @redocly/cli"
  must_accept "redocly lint" node "$work/redocly/node_modules/@redocly/cli/bin/cli.js" lint --extends=minimal schemas/openapi/c3l-ratings.yaml
fi

echo "== GraphQL (graphql npm package)"
npm install --silent --no-audit --no-fund --prefix "$work/node" graphql@16 >/dev/null 2>&1 || fail "npm install graphql"
must_accept "graphql-js buildSchema" env NODE_PATH="$work/node/node_modules" node -e '
const { buildSchema, parse, validate } = require("graphql");
const fs = require("fs");
const schema = buildSchema(fs.readFileSync("schemas/graphql/c3l.graphql", "utf8"));
for (const f of fs.readdirSync("schemas/graphql/examples")) {
  const errors = validate(schema, parse(fs.readFileSync("schemas/graphql/examples/" + f, "utf8")));
  const valid = errors.length === 0;
  // graphql-js cannot see inside the custom scalar: score 0, 351 and 267.5 pass until a server adds the rules.
  const expectValid = f.startsWith("valid-") || /^invalid-score-(zero|351|decimal)/.test(f);
  if (valid !== expectValid) { console.error("unexpected result for " + f); process.exit(1); }
}'

echo "== Python checks (asn1tools, lxml, fastavro, jsonschema, openapi-spec-validator, graphql-core, yangson)"
if "$PYTHON" scripts/check_schemas_more.py "$work/idl"; then pass "python checks"; else fail "python checks"; fi

if [ "$failed" -ne 0 ]; then echo "schema checks FAILED"; exit 1; fi
echo "all schema checks passed"
