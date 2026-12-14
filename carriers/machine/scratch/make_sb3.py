"""Generate the Scratch 3 project (.sb3, a zip holding project.json) with a custom block "band of (n)".

Usage: python make_sb3.py OUT_FILE.sb3
The project has two variables, `score` (input) and `result` (output). The green flag calls `band of (score)`, which
sets `result` to the band number 1 to 5, or to 0 if the number is not a whole number from 1 to 350.
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

PROCCODE = "band of %s"
# The schema requires one costume per target; this one is an empty 1 by 1 vector image.
COSTUME_SVG = b'<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"></svg>'
COSTUME_MD5 = hashlib.md5(COSTUME_SVG).hexdigest()  # Scratch names assets by MD5; not used for security
COSTUME = {"assetId": COSTUME_MD5, "name": "empty", "md5ext": COSTUME_MD5 + ".svg", "dataFormat": "svg",
           "rotationCenterX": 0, "rotationCenterY": 0}


def _block(opcode, **kw):
    block = {"opcode": opcode, "next": None, "parent": None, "inputs": {}, "fields": {}, "shadow": False, "topLevel": False}
    block.update(kw)
    return block


def build_project() -> dict:
    score_id, result_id = "var-score", "var-result"
    n_arg = lambda: [3, "arg-n", [4, ""]]  # noqa: E731  (a reporter inside a number input)
    blocks = {
        # when green flag clicked, band of (score)
        "flag": _block("event_whenflagclicked", next="call", topLevel=True, x=0, y=0),
        "call": _block(
            "procedures_call",
            parent="flag",
            inputs={"arg-in": [3, "get-score", [10, ""]]},
            mutation={"tagName": "mutation", "children": [], "proccode": PROCCODE,
                      "argumentids": json.dumps(["arg-in"]), "warp": "false"},
        ),
        "get-score": _block("data_variable", parent="call", fields={"VARIABLE": ["score", score_id]}),
        # define band of (n)
        "define": _block("procedures_definition", next="branch", topLevel=True, x=0, y=300,
                         inputs={"custom_block": [1, "proto"]}),
        "proto": _block(
            "procedures_prototype", parent="define", shadow=True,
            inputs={"arg-in": [1, "arg-shadow"]},
            mutation={"tagName": "mutation", "children": [], "proccode": PROCCODE,
                      "argumentids": json.dumps(["arg-in"]), "argumentnames": json.dumps(["n"]),
                      "argumentdefaults": json.dumps([""]), "warp": "false"},
        ),
        "arg-shadow": _block("argument_reporter_string_number", parent="proto", shadow=True, fields={"VALUE": ["n", None]}),
        # if <<(n) < 1> or <(n) > 350>> or <not <(n) = (round (n))>> then result = 0 else result = ceiling of (n / 70)
        "branch": _block(
            "control_if_else", parent="define",
            inputs={"CONDITION": [2, "or-outer"], "SUBSTACK": [2, "set-zero"], "SUBSTACK2": [2, "set-band"]},
        ),
        "or-outer": _block("operator_or", parent="branch", inputs={"OPERAND1": [2, "or-inner"], "OPERAND2": [2, "not"]}),
        "or-inner": _block("operator_or", parent="or-outer", inputs={"OPERAND1": [2, "lt"], "OPERAND2": [2, "gt"]}),
        "lt": _block("operator_lt", parent="or-inner", inputs={"OPERAND1": [3, "arg-lt", [10, ""]], "OPERAND2": [1, [10, "1"]]}),
        "arg-lt": _block("argument_reporter_string_number", parent="lt", fields={"VALUE": ["n", None]}),
        "gt": _block("operator_gt", parent="or-inner", inputs={"OPERAND1": [3, "arg-gt", [10, ""]], "OPERAND2": [1, [10, "350"]]}),
        "arg-gt": _block("argument_reporter_string_number", parent="gt", fields={"VALUE": ["n", None]}),
        "not": _block("operator_not", parent="or-outer", inputs={"OPERAND": [2, "eq"]}),
        "eq": _block("operator_equals", parent="not", inputs={"OPERAND1": [3, "arg-eq", [10, ""]], "OPERAND2": [3, "round", [10, ""]]}),
        "arg-eq": _block("argument_reporter_string_number", parent="eq", fields={"VALUE": ["n", None]}),
        "round": _block("operator_round", parent="eq", inputs={"NUM": [3, "arg-round", [4, ""]]}),
        "arg-round": _block("argument_reporter_string_number", parent="round", fields={"VALUE": ["n", None]}),
        "set-zero": _block("data_setvariableto", parent="branch", inputs={"VALUE": [1, [10, "0"]]},
                           fields={"VARIABLE": ["result", result_id]}),
        "set-band": _block("data_setvariableto", parent="branch", inputs={"VALUE": [3, "ceil", [10, ""]]},
                           fields={"VARIABLE": ["result", result_id]}),
        "ceil": _block("operator_mathop", parent="set-band", inputs={"NUM": [3, "div", [4, ""]]}, fields={"OPERATOR": ["ceiling", None]}),
        "div": _block("operator_divide", parent="ceil", inputs={"NUM1": [3, "arg-div", [4, ""]], "NUM2": [1, [4, "70"]]}),
        "arg-div": _block("argument_reporter_string_number", parent="div", fields={"VALUE": ["n", None]}),
    }
    stage = {
        "isStage": True, "name": "Stage", "variables": {score_id: ["score", 0], result_id: ["result", 0]},
        "lists": {}, "broadcasts": {}, "blocks": {}, "comments": {}, "currentCostume": 0, "costumes": [COSTUME],
        "sounds": [], "volume": 100, "layerOrder": 0, "tempo": 60, "videoTransparency": 50,
        "videoState": "on", "textToSpeechLanguage": None,
    }
    sprite = {
        "isStage": False, "name": "Band", "variables": {}, "lists": {}, "broadcasts": {}, "blocks": blocks,
        "comments": {}, "currentCostume": 0, "costumes": [COSTUME], "sounds": [], "volume": 100, "layerOrder": 1,
        "visible": True, "x": 0, "y": 0, "size": 100, "direction": 90, "draggable": False, "rotationStyle": "all around",
    }
    return {"targets": [stage, sprite], "monitors": [], "extensions": [],
            "meta": {"semver": "3.0.0", "vm": "0.2.0", "agent": ""}}


def project_json() -> str:
    return json.dumps(build_project(), indent=1, sort_keys=False) + "\n"


def write_sb3(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    info = zipfile.ZipInfo("project.json", date_time=(1980, 1, 1, 0, 0, 0))  # fixed stamp: same bytes every run
    info.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(info, project_json())
        asset = zipfile.ZipInfo(COSTUME["md5ext"], date_time=(1980, 1, 1, 0, 0, 0))
        z.writestr(asset, COSTUME_SVG)


if __name__ == "__main__":
    write_sb3(Path(sys.argv[1]))
