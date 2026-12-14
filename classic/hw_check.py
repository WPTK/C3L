#!/usr/bin/env python3
"""Compare the output of a hardware testbench with the shared C3L vectors.

Usage: hw_check.py <dump file> <vectors directory>

The dump has one line per 9-bit input: "DUMP <score> <valid> <band> <quarter>", 512 lines.
Checks, against classic/_vectors:
  band.tsv        band number of each of the 350 scores
  rounded.tsv     quarter-star steps of each of the 350 scores
  validate.tsv    the valid flag for every integer case that fits in 9 bits
and that every input outside 1 to 350 has valid 0, band 0 and quarter 0.
Exits with status 1 on any mismatch.
"""

import sys
from pathlib import Path

BANDS = {"Poor": 1, "Fair": 2, "Average": 3, "Good": 4, "Excellent": 5}


def rows(directory: Path, name: str):
    text = (directory / f"{name}.tsv").read_bytes().decode("ascii")
    return [line.split("\t") for line in text.split("\n") if line]


def main(argv) -> int:
    dump_path, directory = Path(argv[1]), Path(argv[2])
    dump = {}
    for line in dump_path.read_text(encoding="ascii").splitlines():
        if line.startswith("DUMP "):
            _, w, valid, band, quarter = line.split()
            dump[int(w)] = (int(valid), int(band), int(quarter))
    if sorted(dump) != list(range(512)):
        print(f"expected 512 DUMP lines, found {len(dump)}", file=sys.stderr)
        return 1

    replayed = 0
    failures = []

    for score, name in rows(directory, "band"):
        replayed += 1
        if dump[int(score)][1] != BANDS[name]:
            failures.append(f"band {score}: got {dump[int(score)][1]}, want {BANDS[name]}")

    for score, _half, quarter, *_rest in rows(directory, "rounded"):
        replayed += 1
        if dump[int(score)][2] != int(quarter):
            failures.append(f"quarter {score}: got {dump[int(score)][2]}, want {quarter}")

    not_representable = 0
    for kind, value, valid in rows(directory, "validate"):
        if kind == "int" and 0 <= int(value) <= 511:
            replayed += 1
            if dump[int(value)][0] != int(valid):
                failures.append(f"valid {value}: got {dump[int(value)][0]}, want {valid}")
        else:
            not_representable += 1

    for w in list(range(0, 1)) + list(range(351, 512)):
        replayed += 1
        if dump[w] != (0, 0, 0):
            failures.append(f"out of range {w}: got {dump[w]}, want (0, 0, 0)")

    for line in failures[:10]:
        print("FAIL", line)
    print(
        f"c3l hardware: {replayed} vectors replayed, {len(failures)} failed, "
        f"{not_representable} not representable in 9 bits"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
