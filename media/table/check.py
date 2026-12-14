"""Check the serialization regular expression against the parse vectors.

Usage: python media/table/check.py ENGINE

ENGINE is one of: python, grep, node. Every parse vector must match the regular
expression exactly when the vector expects a score. The python engine also
checks that the CSV table agrees with the rounded and band vectors.

grep reads one line at a time, so vector inputs that contain a line break are
not sent to it; python and node check those.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

REGEX = (HERE / "c3l-regex.txt").read_text(encoding="utf-8").strip()
VECTORS = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))
PARSE = VECTORS["parse"]


def check_python() -> list[str]:
    # Python's $ also matches before a final line feed; \Z does not.
    pattern = re.compile(REGEX.replace("$", r"\Z"))
    return [
        case["input"]
        for case in PARSE
        if bool(pattern.match(case["input"])) != ("error" not in case)
    ]


def check_grep() -> list[str]:
    cases = [c for c in PARSE if "\n" not in c["input"] and "\r" not in c["input"]]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "inputs.txt"
        path.write_bytes(("\n".join(c["input"] for c in cases) + "\n").encode("utf-8"))
        run = subprocess.run(
            ["grep", "-n", "-E", REGEX, str(path)],
            capture_output=True,
            env={"LC_ALL": "C.UTF-8", "PATH": "/usr/bin:/bin"},
        )
    if run.returncode not in (0, 1):
        raise SystemExit(f"grep failed: {run.stderr.decode()}")
    matched = {int(line.split(b":", 1)[0]) for line in run.stdout.splitlines()}
    print(f"grep: {len(cases)} of {len(PARSE)} vectors sent (line breaks excluded)")
    return [
        c["input"]
        for number, c in enumerate(cases, start=1)
        if (number in matched) != ("error" not in c)
    ]


def check_node() -> list[str]:
    run = subprocess.run(
        [
            "node",
            str(HERE / "check_regex.js"),
            str(HERE / "c3l-regex.txt"),
            str(ROOT / "vectors" / "c3l-vectors.json"),
        ],
        capture_output=True,
        text=True,
    )
    sys.stdout.write(run.stdout)
    if run.returncode not in (0, 1):
        raise SystemExit(f"node failed: {run.stderr}")
    return [line for line in run.stderr.splitlines() if line]


def check_table() -> list[str]:
    rounded = {c["score"]: c for c in VECTORS["rounded"]}
    bands = {c["score"]: c["band"] for c in VECTORS["band"]}
    problems = []
    rows = (HERE / "c3l-table.csv").read_text(encoding="utf-8").splitlines()[1:]
    if len(rows) != 350:
        problems.append(f"table has {len(rows)} rows")
    for row in rows:
        score, text, band, half, quarter, ten, hundred = row.split(",")
        n = int(score)
        want = rounded[n]
        expected = (
            f"{n}/350",
            bands[n],
            want["half_stars"],
            want["quarter_stars"],
            want["ten_point"],
            str(want["hundred_point"]),
        )
        if (text, band, half, quarter, ten, hundred) != expected:
            problems.append(row)
    return problems


def main(engine: str) -> int:
    checks = {"python": check_python, "grep": check_grep, "node": check_node}
    if engine not in checks:
        raise SystemExit("usage: check.py python|grep|node")
    failures = checks[engine]()
    if engine == "python":
        failures += ["table: " + p for p in check_table()]
    for item in failures:
        print(f"MISMATCH {engine}: {item!r}", file=sys.stderr)
    print(f"{engine}: {len(PARSE)} parse vectors, {len(failures)} mismatches")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
