"""behave environment: make the reference implementation importable without installing it."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def before_all(context):
    src = str(ROOT / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    context.root = ROOT