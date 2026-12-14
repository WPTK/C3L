"""Encodings of the C3L serialization in older and unusual signalling systems.

Every encoder here is standard-library only and takes its serialization from
the reference implementation in src/c3l.
"""

import sys
from pathlib import Path

_SRC = str(Path(__file__).resolve().parent.parent / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
