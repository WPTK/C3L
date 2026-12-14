"""Validate the schemas under schemas/ with real tools, and their examples.

Needs: asn1tools, lxml, fastavro, jsonschema, openapi-spec-validator,
graphql-core, pyyaml, yangson. The command-line tools (jing, trang, buf,
protoc, pyang) are run by scripts/check_schemas_more.sh.

Every valid example must pass and every invalid example must fail. Exit status
is 1 if anything is wrong.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = ROOT / "schemas"
failures: list[str] = []
passed = 0


def check(label: str, ok: bool) -> None:
    global passed
    if ok:
        passed += 1
        print(f"ok    {label}")
    else:
        failures.append(label)
        print(f"FAIL  {label}")


def examples(folder: str, pattern: str):
    found = sorted((SCHEMAS / folder / "examples").glob(pattern))
    check(f"{folder}: examples found", len(found) >= 4)
    return found


def expect(label: str, path: Path, accepted: bool) -> None:
    """A valid-* example must be accepted, an invalid-* example rejected."""
    check(f"{label}: {path.name}", accepted == path.name.startswith("valid-"))


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# --- ASN.1: DER and UPER with constraint checking --------------------------

def check_asn1() -> None:
    import asn1tools

    for codec in ("der", "uper", "jer"):
        spec = asn1tools.compile_files(str(SCHEMAS / "asn1" / "c3l.asn"), codec)
        for path in examples("asn1", "*.json"):
            try:
                data = load(path)
                encoded = spec.encode("C3LRecord", data, check_constraints=True)
                accepted = spec.decode("C3LRecord", encoded) is not None
            except Exception:
                accepted = False
            expect(f"asn1 {codec}", path, accepted)
        if codec != "jer":
            for value in (1, 267, 350):
                encoded = spec.encode("C3LScore", value, check_constraints=True)
                check(f"asn1 {codec} round trip {value}", spec.decode("C3LScore", encoded) == value)
            for value in (0, 351):
                try:
                    spec.encode("C3LScore", value, check_constraints=True)
                    rejected = False
                except Exception:
                    rejected = True
                check(f"asn1 {codec} rejects {value}", rejected)
    der = asn1tools.compile_files(str(SCHEMAS / "asn1" / "c3l.asn"), "der")
    uper = asn1tools.compile_files(str(SCHEMAS / "asn1" / "c3l.asn"), "uper")
    check("asn1 DER 267 is 0202010b", der.encode("C3LScore", 267).hex() == "0202010b")
    check("asn1 UPER 267 is 8500", uper.encode("C3LScore", 267).hex() == "8500")


# --- XML: XSD, RELAX NG (via lxml), Schematron -----------------------------

def check_xml() -> None:
    from lxml import etree, isoschematron

    xsd = etree.XMLSchema(etree.parse(str(SCHEMAS / "xsd" / "c3l.xsd")))
    for path in examples("xsd", "*.xml"):
        expect("xsd", path, xsd.validate(etree.parse(str(path))))

    rng = etree.RelaxNG(etree.parse(str(SCHEMAS / "relaxng" / "c3l.rng")))
    sch = isoschematron.Schematron(etree.parse(str(SCHEMAS / "relaxng" / "c3l.sch")))
    for path in examples("relaxng", "*.xml"):
        doc = etree.parse(str(path))
        expect("relaxng grammar+schematron", path, rng.validate(doc) and sch.validate(doc))
        if path.name in ("invalid-band-mismatch.xml", "invalid-serialized-mismatch.xml"):
            # These are valid for the grammar; only Schematron rejects them.
            check(f"relaxng grammar alone accepts {path.name}", rng.validate(doc))
            check(f"schematron rejects {path.name}", not sch.validate(doc))


# --- Avro -------------------------------------------------------------------

def check_avro() -> None:
    import fastavro
    from fastavro.schema import to_parsing_canonical_form

    schema = fastavro.parse_schema(load(SCHEMAS / "avro" / "c3l.avsc"))
    for path in examples("avro", "*.json"):
        try:
            fastavro.validate(load(path), schema)
            accepted = True
        except Exception:
            accepted = False
        expect("avro", path, accepted)
    # Ranges are not enforced: score 0 and 351 serialize without error.
    for value in (0, 351):
        fastavro.validate({"title": "t", "score": value}, schema)
    check("avro does not enforce the range (0 and 351 validate)", True)

    # The IDL, compiled by avro-tools into ./idl-out, must equal the .avsc.
    idl_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if idl_dir and (idl_dir / "Rating.avsc").exists():
        generated = fastavro.parse_schema(load(idl_dir / "Rating.avsc"))
        same = to_parsing_canonical_form(generated) == to_parsing_canonical_form(schema)
        check("avro .avdl and .avsc describe the same record", same)


# --- OpenAPI ----------------------------------------------------------------

def check_openapi() -> None:
    import jsonschema
    import yaml
    from openapi_spec_validator import validate

    document = yaml.safe_load((SCHEMAS / "openapi" / "c3l-ratings.yaml").read_text(encoding="utf-8"))
    validate(document)
    check("openapi 3.1 description is valid", True)
    wrapper = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "components": document["components"],
        "$ref": "#/components/schemas/Rating",
    }
    validator = jsonschema.Draft202012Validator(wrapper)
    for path in examples("openapi", "*.json"):
        expect("openapi Rating schema", path, validator.is_valid(load(path)))
    # Query parameters use the same Score schema.
    score = jsonschema.Draft202012Validator(
        {"components": document["components"], "$ref": "#/components/schemas/Score"}
    )
    check("openapi Score accepts 1, 350", score.is_valid(1) and score.is_valid(350))
    check("openapi Score rejects 0, 351, 267.5", not any(score.is_valid(v) for v in (0, 351, 267.5)))


# --- GraphQL ----------------------------------------------------------------

def check_graphql() -> None:
    from graphql import (
        GraphQLError,
        build_schema,
        graphql_sync,
        parse,
        validate,
    )
    from graphql.language import FloatValueNode, IntValueNode

    sdl = (SCHEMAS / "graphql" / "c3l.graphql").read_text(encoding="utf-8")
    schema = build_schema(sdl)
    check("graphql SDL builds", True)

    # The SDL cannot hold the scalar rules. Attach them, as a server would.
    def parse_value(value):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 350:
            raise GraphQLError(f"C3LScore must be an integer from 1 to 350, got {value!r}")
        return value

    def parse_literal(node, variables=None):
        if not isinstance(node, IntValueNode):
            raise GraphQLError("C3LScore must be an integer literal")
        return parse_value(int(node.value))

    scalar = schema.type_map["C3LScore"]
    scalar.serialize = parse_value
    scalar.parse_value = parse_value
    scalar.parse_literal = parse_literal
    _ = FloatValueNode

    for path in examples("graphql", "*.graphql"):
        errors = validate(schema, parse(path.read_text(encoding="utf-8")))
        expect("graphql query validation", path, not errors)

    data = {
        "ratings": lambda info, **args: [
            {"id": "r1", "title": "t", "score": args.get("minScore") or 267}
        ],
    }
    result = graphql_sync(schema, "{ ratings(minScore: 211) { score } }", root_value=data)
    check("graphql scalar accepts 211", not result.errors)
    result = graphql_sync(schema, "query($s: C3LScore) { ratings(minScore: $s) { score } }",
                          root_value=data, variable_values={"s": 351})
    check("graphql scalar rejects variable 351", bool(result.errors))
    result = graphql_sync(schema, "query($s: C3LScore) { ratings(minScore: $s) { score } }",
                          root_value=data, variable_values={"s": 267.5})
    check("graphql scalar rejects variable 267.5", bool(result.errors))


# --- YANG instance data ------------------------------------------------------

def check_yang() -> None:
    from yangson import DataModel
    from yangson.enumerations import ContentType, ValidationScope

    folder = SCHEMAS / "yang"
    model = DataModel.from_file(str(folder / "yang-library.json"), [str(folder)])
    for path in examples("yang", "*.json"):
        if path.name == "yang-library.json":
            continue
        try:
            instance = model.from_raw(load(path))
            instance.validate(ValidationScope.all, ContentType.config)
            accepted = True
        except Exception:
            accepted = False
        expect("yang instance data (yangson)", path, accepted)


# --- Protocol Buffers: text-format examples must parse ----------------------

def check_protobuf() -> None:
    folder = SCHEMAS / "protobuf"
    for path in examples("protobuf", "*.txtpb"):
        done = subprocess.run(
            [sys.executable, "-m", "grpc_tools.protoc", f"-I{folder}", "--encode=c3l.v1.Rating",
             str(folder / "c3l" / "v1" / "c3l.proto")],
            input=path.read_bytes(), capture_output=True,
        )
        expect("protobuf text format encodes", path, done.returncode == 0 and len(done.stdout) > 0)


def main() -> int:
    steps = [check_asn1, check_xml, check_avro, check_openapi, check_graphql, check_yang, check_protobuf]
    for step in steps:
        try:
            step()
        except Exception as error:  # a crash in a step is a failure, not a skip
            failures.append(f"{step.__name__} crashed: {error!r}")
            print(f"FAIL  {step.__name__} crashed: {error!r}")
    print(f"\n{passed} checks passed, {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
