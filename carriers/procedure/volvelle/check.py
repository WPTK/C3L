"""Generate the volvelle into OUT_DIR/carriers/ and check its geometry by parsing the SVG.

Usage: check.py [OUT_DIR]. Also checks that the SVG file committed in this folder is current.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import volvelle as v  # noqa: E402

failures = 0
text = v.render()
for problem in v.verify(text, c3l):
    print(f"FAIL {v.NAME}: {problem}")
    failures += 1
committed = (HERE / v.NAME).read_bytes().decode("utf-8").replace("\r\n", "\n")
if committed != text:
    print(f"FAIL {v.NAME}: committed file is out of date; run python volvelle.py")
    failures += 1
if len(sys.argv) > 1:
    v.main(str(Path(sys.argv[1]) / "carriers"))
print(f"volvelle: 350 cell edges, 70 labels, 5 sectors, window and pointer checked, {failures} failures")
sys.exit(1 if failures else 0)
