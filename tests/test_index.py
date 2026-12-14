"""The index page and the README table are generated from site/versions.json."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_index_and_readme_are_current():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_index.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout


def test_every_listed_source_exists():
    versions = json.loads((ROOT / "site" / "versions.json").read_text(encoding="utf-8"))
    assert versions
    for version in versions:
        if version["repo"]:
            path = ROOT / version["repo"]
            assert path.is_dir() if version["tree"] else path.is_file(), version["repo"]
