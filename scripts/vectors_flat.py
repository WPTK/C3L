#!/usr/bin/env python3
"""Write tab-separated test vectors for languages that cannot read JSON.

Usage:
    python scripts/vectors_flat.py            write impl/_vectors/*.tsv
    python scripts/vectors_flat.py --check    exit 1 if a file is out of date

Input is vectors/c3l-vectors.json. Output is ASCII with LF line ends, one file
per operation, one case per line, fields separated by one tab. A rejected input
has the expected result ERR. The format is described in impl/_vectors/README.md.

JSON values are written as their JSON text, so that an implementation sees the
same distinction the JSON file makes between 267, 267.5, "267" and null. A
parse input is written as hexadecimal UTF-8 bytes, because it can contain tabs,
newlines and non-ASCII characters; the third field of a parse line repeats it
as an escaped string for readers and is ignored by programs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "vectors" / "c3l-vectors.json"
OUTPUT = ROOT / "impl" / "_vectors"
ERR = "ERR"


def jtext(value: object) -> str:
    """JSON text of a value, ASCII only, no spaces."""
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


def result(case: dict, key: str) -> str:
    return ERR if case.get("error") else str(case[key])


def build(data: dict) -> dict[str, str]:
    files: dict[str, list[str]] = {}

    files["validate"] = [
        f"{jtext(c['input'])}\t{1 if c['valid'] else 0}" for c in data["validate"]
    ]
    files["band"] = [f"{c['score']}\t{c['band']}" for c in data["band"]]
    files["parse"] = [
        "\t".join(
            (c["input"].encode("utf-8").hex(), result(c, "score"), jtext(c["input"]))
        )
        for c in data["parse"]
    ]
    files["serialize"] = [
        f"{jtext(c['score'])}\t{result(c, 'text')}" for c in data["serialize"]
    ]
    files["aggregate"] = [
        ",".join(jtext(s) for s in c["scores"]) + "\t" + result(c, "score")
        for c in data["aggregate"]
    ]
    files["from_scale"] = [
        f"{c['value']}\t{c['max']}\t{result(c, 'score')}" for c in data["from_scale"]
    ]
    files["rounded"] = [
        f"{c['score']}\t{c['half_stars']}\t{c['quarter_stars']}\t{c['ten_point']}\t{c['hundred_point']}"
        for c in data["rounded"]
    ]
    return {name + ".tsv": "\n".join(lines) + "\n" for name, lines in files.items()}


def generate() -> dict[str, str]:
    text = SOURCE.read_bytes().decode("utf-8")
    return build(json.loads(text))


def main(argv: list[str]) -> int:
    files = generate()
    if "--check" in argv:
        bad = []
        for name, text in files.items():
            path = OUTPUT / name
            current = (
                path.read_bytes().decode("ascii").replace("\r\n", "\n") if path.exists() else None
            )
            if current != text:
                bad.append(name)
        extra = sorted(p.name for p in OUTPUT.glob("*.tsv") if p.name not in files)
        if bad or extra:
            print(f"out of date: {bad + extra}; run scripts/vectors_flat.py", file=sys.stderr)
            return 1
        return 0
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUTPUT / name).write_bytes(text.encode("ascii"))
    print(f"wrote {len(files)} files to {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
