"""Generate the slide rules into OUT_DIR/carriers/ and check tick coordinates against the exact conversion.

Usage: check.py [OUT_DIR]. Also checks that the SVG files committed in this folder are current.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import slide_rule as sr  # noqa: E402

failures = 0
linear, circular = sr.render_linear(), sr.render_circular()
for name, text, verify in ((sr.LINEAR_NAME, linear, sr.verify_linear), (sr.CIRCULAR_NAME, circular, sr.verify_circular)):
    for problem in verify(text, c3l):
        print(f"FAIL {name}: {problem}")
        failures += 1
    committed = (HERE / name).read_bytes().decode("utf-8").replace("\r\n", "\n")
    if committed != text:
        print(f"FAIL {name}: committed file is out of date; run python slide_rule.py")
        failures += 1
if len(sys.argv) > 1:
    sr.main(str(Path(sys.argv[1]) / "carriers"))
print(f"slide-rule: 350 + 21 linear ticks and 350 + 20 circular ticks checked, {failures} failures")
sys.exit(1 if failures else 0)
