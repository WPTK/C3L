"""Export STL with OpenSCAD and check the marker position.

Usage: python media/openscad/check.py [--out DIR] [SCORE ...]

For each score (default 1, 70, 71, 267, 350) runs
`openscad -D score=N -o slider-N.stl slider.scad`, then checks:
  - the echoed marker_x equals N * 0.6, exactly as the model computes it;
  - the STL's highest vertices, which belong to the marker alone, are centred
    at that x, to 1e-3 mm;
  - the STL's x extent is the ruler plus its margins.
An out-of-range score must make openscad fail.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402
from generate import PITCH  # noqa: E402

ECHO = re.compile(r'ECHO: "marker_x", ([-0-9.e+]+)')
VERTEX = re.compile(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)")


def run_openscad(score: int, stl: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["openscad", "-D", f"score={score}", "-o", str(stl), str(HERE / "slider.scad")],
        capture_output=True,
        text=True,
    )


def check_score(score: int, stl: Path) -> list[str]:
    run = run_openscad(score, stl)
    if run.returncode != 0:
        return [f"{score}: openscad failed: {run.stderr[-600:]}"]
    problems = []
    echoed = ECHO.search(run.stderr + run.stdout)
    if not echoed:
        return [f"{score}: no marker_x echo in output: {run.stderr[-600:]}"]
    want = score * float(PITCH)
    if abs(float(echoed.group(1)) - want) > 1e-9:
        problems.append(f"{score}: echoed marker_x {echoed.group(1)}, expected {want}")
    vertices = [tuple(map(float, m.groups())) for m in VERTEX.finditer(stl.read_text())]
    if not vertices:
        return problems + [f"{score}: STL has no vertices"]
    top = max(v[2] for v in vertices)
    xs = [v[0] for v in vertices if abs(v[2] - top) < 1e-6]
    centre = (min(xs) + max(xs)) / 2
    if abs(centre - want) > 1e-3 or abs((max(xs) - min(xs)) - 1.2) > 1e-3:
        problems.append(f"{score}: marker spans {min(xs)} to {max(xs)}, expected centre {want}")
    lo, hi = min(v[0] for v in vertices), max(v[0] for v in vertices)
    if abs(lo + 3) > 1e-3 or abs(hi - (350 * float(PITCH) + 3)) > 1e-3:
        problems.append(f"{score}: x extent {lo} to {hi}")
    return problems


def main(argv: list[str]) -> int:
    out = None
    if "--out" in argv:
        index = argv.index("--out")
        out = Path(argv[index + 1])
        argv = argv[:index] + argv[index + 2 :]
    scores = [int(a) for a in argv] or [1, 70, 71, 267, 350]
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        target = out or Path(tmp)
        target.mkdir(parents=True, exist_ok=True)
        for score in scores:
            c3l.validate(score)
            problems += check_score(score, target / f"slider-{score}.stl")
        for bad in (0, 351):
            if run_openscad(bad, Path(tmp) / "bad.stl").returncode == 0:
                problems.append(f"score {bad} should be rejected")
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"openscad: {len(scores)} STL exports checked, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
