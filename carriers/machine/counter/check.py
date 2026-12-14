"""Run the counter machine on every score 1..350 and on inputs that must be rejected."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import counter  # noqa: E402

text = (HERE / "c3l-band.cm").read_bytes().decode("utf-8").replace("\r\n", "\n")
failures = 0
if text != counter.generate():
    print("FAIL: c3l-band.cm is out of date; run python counter.py")
    failures += 1
program = counter.parse_program(text)
most = 0
for score in range(0, 1001):
    verdict, regs, steps = counter.run(program, {"r0": score})
    most = max(most, steps)
    if c3l.is_valid(score):
        want = (c3l.BANDS.index(c3l.band(score)) + 1, "accept")
        got = (regs["r1"], verdict)
    else:
        want, got = "reject", verdict
    if got != want:
        print(f"FAIL {score}: got {got}, want {want}")
        failures += 1
print(f"counter: {len(program['code'])} instructions, inputs 0..1000, at most {most} steps, {failures} failures")
sys.exit(1 if failures else 0)
