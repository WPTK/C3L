#!/usr/bin/env python3
"""Write a WebAssembly script that replays the flat C3L vectors against an assembled c3l.wasm.

Usage: gen_wast.py <c3l.wasm> <vectors directory> <output .wast>

The script embeds the binary module, so the file under test is the one wat2wasm produced.
Run it with spectest-interp. Rows the integer-only module cannot take are counted and
reported: non-integer inputs, text parsing and serializing, lists that are not exactly two
scores, and scale values with decimal places.
"""

import sys
from pathlib import Path

BANDS = {"Poor": 1, "Fair": 2, "Average": 3, "Good": 4, "Excellent": 5}


def rows(directory: Path, name: str):
    text = (directory / f"{name}.tsv").read_bytes().decode("ascii")
    return [line.split("\t") for line in text.split("\n") if line]


def main(argv):
    wasm_path, directory, out_path = Path(argv[1]), Path(argv[2]), Path(argv[3])
    module = "".join(f"\\{b:02x}" for b in wasm_path.read_bytes())
    lines = [f'(module binary "{module}")']
    skipped = {}

    def expect(func, args, want):
        parts = " ".join(f"({t}.const {v})" for t, v in args)
        lines.append(f'(assert_return (invoke "{func}" {parts}) (i32.const {want}))')

    def skip(name):
        skipped[name] = skipped.get(name, 0) + 1

    for kind, value, valid in rows(directory, "validate"):
        if kind == "int":
            expect("valid", [("i32", value)], valid)
        else:
            skip("validate")

    for score, name in rows(directory, "band"):
        expect("band", [("i32", score)], BANDS[name])

    for _ in rows(directory, "parse"):
        skip("parse")
    for _ in rows(directory, "serialize"):
        skip("serialize")

    for tokens, expected in rows(directory, "aggregate"):
        parts = tokens.split(",")
        if len(parts) == 2 and all(p.lstrip("-").isdigit() for p in parts):
            expect("mean2", [("i32", p) for p in parts], -1 if expected == "ERR" else expected)
        else:
            skip("aggregate")

    for _v, _m, vu, vp, mu, mp, expected in rows(directory, "from_scale"):
        if vp == "0" and mp == "0":
            expect("from_scale", [("i64", vu), ("i64", mu)], -1 if expected == "ERR" else expected)
        else:
            skip("from_scale")

    for score, half, quarter, tenths, hundred, *_text in rows(directory, "rounded"):
        expect("half_steps", [("i32", score)], half)
        expect("quarter_steps", [("i32", score)], quarter)
        expect("tenths", [("i32", score)], tenths)
        expect("hundred_point", [("i32", score)], hundred)

    out_path.write_text("\n".join(lines) + "\n", encoding="ascii")
    replayed = len(lines) - 1
    print(f"wrote {out_path}: {replayed} assertions")
    for name, count in sorted(skipped.items()):
        print(f"not covered: {name}: {count} cases")


if __name__ == "__main__":
    main(sys.argv)
