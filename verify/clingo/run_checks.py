"""Run every ASP fact check. Expected: UNSAT for each fact, SAT for the controls.

The verdict is read from clingo's own "SATISFIABLE" / "UNSATISFIABLE" line.
Run from anywhere:  python verify/clingo/run_checks.py
"""

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGRAM = HERE / "c3l.lp"

UNSAT = [
    "p1_one_band", "p2_boundaries", "p3_parse_serialize", "p4_mean",
    "p5_from_scale", "p6_no_half", "p7_clamp", "p8_round_trip",
]
SAT = ["witness_naive_round_trip", "negative_control"]
EXPECTED_CHANGED = [w for s in (71, 141, 211, 281) for w in range(s, s + 8)]


def clingo(*files, extra=()):
    exe = shutil.which("clingo")
    base = [exe] if exe else [sys.executable, "-m", "clingo"]
    cmd = [*base, *extra, str(PROGRAM), *map(str, files)]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def verdict(result):
    lines = [line.strip() for line in result.stdout.splitlines()]
    if "UNSATISFIABLE" in lines:
        return "UNSATISFIABLE"
    if "SATISFIABLE" in lines:
        return "SATISFIABLE"
    return "UNKNOWN: " + (result.stderr.strip() or result.stdout.strip())[:200]


def main():
    failures = 0
    for name in UNSAT + SAT:
        label = "UNSATISFIABLE" if name in UNSAT else "SATISFIABLE"
        got = verdict(clingo(HERE / "facts" / f"{name}.lp", extra=["--quiet=2"]))
        ok = got == label
        failures += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: expected {label}, got {got}")
    out = clingo(HERE / "facts" / "count_changed.lp")
    atoms = sorted(
        int(a[len("changed("):-1])
        for line in out.stdout.splitlines()
        for a in line.split()
        if a.startswith("changed(")
    )
    ok = atoms == EXPECTED_CHANGED and len(atoms) == 32
    failures += not ok
    print(f"{'ok  ' if ok else 'FAIL'} changed set: {len(atoms)} scores, first {atoms[:1]}, last {atoms[-1:]}")
    if failures:
        raise SystemExit(f"{failures} check(s) failed")
    print("all clingo checks passed")


if __name__ == "__main__":
    main()
