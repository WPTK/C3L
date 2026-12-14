"""Build the .sb3 and run it headlessly under Node with scratch-vm.

Usage: check.py OUT_DIR. Writes OUT_DIR/carriers/c3l-band.sb3. scratch-vm must be installed so that node can
require it; set NODE_PATH to its node_modules folder if it is not in or above this folder.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
import make_sb3  # noqa: E402


def cases():
    out = [[n, c3l.BANDS.index(c3l.band(n)) + 1] for n in range(1, 351)]
    out += [[n, 0] for n in (0, 351, 352, 400, 1000, -1, -70)]
    out += [[267.5, 0], [0.5, 0], [350.5, 0], [69.5, 0], [70.5, 0]]
    return out


def main(out_dir):
    out = Path(out_dir) / "carriers"
    sb3 = out / "c3l-band.sb3"
    make_sb3.write_sb3(sb3)
    node = shutil.which("node")
    if node is None:
        sys.exit("node is not installed")
    with tempfile.TemporaryDirectory() as tmp:
        cases_file = Path(tmp) / "cases.json"
        cases_file.write_text(json.dumps(cases()), encoding="utf-8")
        done = subprocess.run([node, str(HERE / "run.js"), str(sb3), str(cases_file)], env=os.environ.copy())
    return done.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
