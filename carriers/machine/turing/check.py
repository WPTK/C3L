"""Run the Turing machine on every score 1..350 and on inputs that must be rejected."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import turing  # noqa: E402

text = (HERE / "c3l-band.tm").read_bytes().decode("utf-8").replace("\r\n", "\n")
failures = 0
if text != turing.generate():
    print("FAIL: c3l-band.tm is out of date; run python turing.py")
    failures += 1
table = turing.parse_table(text)
states = {s for s, _ in table["rules"]}
for score in range(1, 351):
    want = ("accept", str(c3l.BANDS.index(c3l.band(score)) + 1))
    got = turing.run(table, str(score))
    if got != want:
        print(f"FAIL {score}: got {got}, want {want}")
        failures += 1
rejects = ["0", "351", "400", "999", "1000", "3500", "00", "01", "007", "070", "", "-5", "1.5", "35 0", "3 5", "abc",
           "267/350", "+267", "2e2", "٢٦٧"]
for bad in rejects:
    got = turing.run(table, bad)
    if got[0] != "reject":
        print(f"FAIL: {bad!r} not rejected: {got}")
        failures += 1
print(f"turing: {len(states)} states, {len(table['rules'])} rules, 350 accepted, {len(rejects)} rejected, {failures} failures")
sys.exit(1 if failures else 0)
