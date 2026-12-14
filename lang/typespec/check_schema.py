#!/usr/bin/env python3
"""Check the JSON Schema that `tsp compile .` emitted into tsp-output/.

First the emitted constraints are compared with the C3L rules (standard library
only). Then every instance in examples/ is validated with the jsonschema
package: valid-*.json has to pass and invalid-*.json has to fail.

    cd lang/typespec && npm install && npx tsp compile . && python check_schema.py

Needs jsonschema 4 or later (pip install jsonschema).
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "tsp-output" / "@typespec" / "json-schema"
BASE = "https://wptk.github.io/C3L/typespec/"
PATTERN = "^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$"


def load(name: str) -> dict:
    return json.loads((OUTPUT / f"{name}.json").read_text(encoding="utf-8"))


def check_constraints() -> None:
    score = load("Score")
    assert score["type"] == "integer", score
    assert (score["minimum"], score["maximum"]) == (1, 350), score
    assert load("SerializedScore")["pattern"] == PATTERN
    assert load("Band")["enum"] == ["Poor", "Fair", "Average", "Good", "Excellent"]
    rating = load("Rating")
    assert rating["required"] == ["title", "score"], rating
    assert rating["additionalProperties"] is False
    assert rating["properties"]["score"]["$ref"] == BASE + "Score.json"
    assert rating["properties"]["serialized"]["$ref"] == BASE + "SerializedScore.json"
    assert rating["properties"]["band"]["$ref"] == BASE + "Band.json"


def check_examples() -> int:
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource

    registry = Registry().with_resources(
        (BASE + path.name, Resource.from_contents(json.loads(path.read_text(encoding="utf-8"))))
        for path in OUTPUT.glob("*.json")
    )
    validator = Draft202012Validator(load("Rating"), registry=registry)
    wrong = 0
    files = sorted((HERE / "examples").glob("*.json"))
    assert files, "no examples found"
    for path in files:
        instance = json.loads(path.read_text(encoding="utf-8"))
        errors = [e.message for e in validator.iter_errors(instance)]
        accepted = not errors
        expected = path.name.startswith("valid-")
        if accepted != expected:
            wrong += 1
        shown = "accepted" if accepted else "rejected (" + errors[0] + ")"
        print(f"{'ok' if accepted == expected else 'WRONG'} {path.name}: {shown}")
    return wrong


def main() -> int:
    check_constraints()
    print("ok: emitted schema carries the C3L bounds, pattern and band names")
    return 1 if check_examples() else 0


if __name__ == "__main__":
    sys.exit(main())
