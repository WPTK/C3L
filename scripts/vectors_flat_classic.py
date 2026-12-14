#!/usr/bin/env python3
"""Write tab-separated copies of the C3L test vectors to classic/_vectors/.

Usage:
    python scripts/vectors_flat_classic.py            write the files
    python scripts/vectors_flat_classic.py --check    exit 1 if a file is out of date

The files are derived from vectors/c3l-vectors.json (standard library only), for
languages that cannot read JSON. Every file is ASCII with LF line ends, one case
per line, fields separated by one tab, and has no header. classic/_vectors/README.md
lists the columns of each file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "vectors" / "c3l-vectors.json"
OUTPUT = ROOT / "classic" / "_vectors"

ERR = "ERR"


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _kind_value(value: object) -> tuple[str, str]:
    """("int", "267") for an integer, ("other", raw JSON text) for anything else."""
    if _is_int(value):
        return "int", str(value)
    return "other", json.dumps(value, ensure_ascii=True)


def _hex(text: str) -> str:
    """"x" followed by the hex of the UTF-8 bytes, so a field is never empty."""
    return "x" + text.encode("utf-8").hex()


def _decimal(text: str) -> tuple[int, int]:
    """Split a decimal string such as "-0.25" into (units, places) = (-25, 2)."""
    sign = -1 if text.startswith("-") else 1
    body = text.lstrip("-")
    whole, _, fraction = body.partition(".")
    return sign * int(whole + fraction), len(fraction)


def _units(text: str, places: int) -> int:
    """The integer behind a fixed-decimal string: "2.50", 2 -> 250."""
    whole, _, fraction = text.partition(".")
    assert len(fraction) == places, (text, places)
    return int(whole + fraction)


def build(data: dict) -> dict[str, list[list[str]]]:
    rows: dict[str, list[list[str]]] = {}

    rows["validate"] = [
        [*_kind_value(c["input"]), "1" if c["valid"] else "0"] for c in data["validate"]
    ]
    rows["band"] = [[str(c["score"]), c["band"]] for c in data["band"]]
    rows["parse"] = [
        [_hex(c["input"]), ERR if c.get("error") else str(c["score"])] for c in data["parse"]
    ]
    rows["serialize"] = [
        [*_kind_value(c["score"]), ERR if c.get("error") else c["text"]]
        for c in data["serialize"]
    ]
    aggregate = []
    for c in data["aggregate"]:
        tokens = ",".join(json.dumps(s, ensure_ascii=True) for s in c["scores"]) or "-"
        aggregate.append([tokens, ERR if c.get("error") else str(c["score"])])
    rows["aggregate"] = aggregate

    from_scale = []
    for c in data["from_scale"]:
        s_units, s_places = _decimal(c["value"])
        m_units, m_places = _decimal(c["max"])
        from_scale.append(
            [
                c["value"], c["max"],
                str(s_units), str(s_places), str(m_units), str(m_places),
                ERR if c.get("error") else str(c["score"]),
            ]
        )
    rows["from_scale"] = from_scale

    rows["rounded"] = [
        [
            str(c["score"]),
            str(_units(c["half_stars"], 1) // 5),  # half-star steps: 0.5 is 1
            str(_units(c["quarter_stars"], 2) // 25),  # quarter-star steps: 0.25 is 1
            str(_units(c["ten_point"], 1)),  # tenths
            c["hundred_point"],
            c["half_stars"], c["quarter_stars"], c["ten_point"],
        ]
        for c in data["rounded"]
    ]
    return rows


def generate() -> dict[str, str]:
    """File name -> file text, for every file under classic/_vectors/."""
    data = json.loads(SOURCE.read_bytes().decode("utf-8"))
    out = {}
    for name, table in build(data).items():
        for row in table:
            assert all("\t" not in f and "\n" not in f for f in row), row
        out[f"{name}.tsv"] = "".join("\t".join(row) + "\n" for row in table)
    return out


def main(argv: list[str]) -> int:
    files = generate()
    if "--check" in argv:
        stale = [
            n for n, t in files.items()
            if not (OUTPUT / n).exists() or (OUTPUT / n).read_bytes().decode("utf-8") != t
        ]
        if stale:
            print(f"out of date: {', '.join(stale)}; run scripts/vectors_flat_classic.py",
                  file=sys.stderr)
            return 1
        return 0
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (OUTPUT / name).write_bytes(text.encode("utf-8"))
        print(f"wrote {OUTPUT / name} ({len(text.splitlines())} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
