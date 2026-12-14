"""Check c3l.lambda for every score 1..350 and for 0 and 351..400, by normal-order reduction and by closures."""

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import lam  # noqa: E402

defs = lam.parse_definitions((HERE / "c3l.lambda").read_text(encoding="utf-8"))
failures = 0
steps = 0
start = time.time()
for n in range(0, 401):
    want_band = c3l.BANDS.index(c3l.band(n)) + 1 if c3l.is_valid(n) else 0
    for label, term, want in (("band", defs["band"], lam.church(want_band)),
                              ("validate", defs["validate"], defs["true"] if c3l.is_valid(n) else defs["false"])):
        applied = lam.app(term, lam.church(n))
        counter = [0]
        got = lam.normal_form(applied, counter)
        steps += counter[0]
        if got != lam.normal_form(want):
            print(f"FAIL normal order {label} {n}")
            failures += 1
    # The same through Python closures.
    if lam.decode_python_church(lam.evaluate(lam.app(defs["band"], lam.church(n)))) != want_band:
        print(f"FAIL closures band {n}")
        failures += 1
    if lam.evaluate(lam.app(defs["validate"], lam.church(n)))(True)(False) is not c3l.is_valid(n):
        print(f"FAIL closures validate {n}")
        failures += 1
print(f"lambda: 401 inputs x 2 definitions by normal order ({steps} beta steps) and by closures, "
      f"{time.time() - start:.1f} s, {failures} failures")
sys.exit(1 if failures else 0)
