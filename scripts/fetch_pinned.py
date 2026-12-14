#!/usr/bin/env python3
"""Download the files named in a manifest and check each against its SHA-256.

    python3 scripts/fetch_pinned.py BASE_URL MANIFEST DEST_DIR

MANIFEST has one "SHA256  relative/path" line per file (blank lines and lines
starting with # are skipped). A file already in DEST_DIR with the right hash is
not downloaded again. Any mismatch is an error: the pinned copy is the one that
was reviewed. Standard library only.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main(argv):
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    base, manifest, dest = argv[1].rstrip("/") + "/", Path(argv[2]), Path(argv[3])
    failed = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        want, rel = line.split(None, 1)
        target = dest / rel
        if target.is_file() and sha256(target.read_bytes()) == want:
            continue
        with urllib.request.urlopen(base + rel, timeout=60) as response:
            data = response.read()
        if sha256(data) != want:
            print("hash mismatch for %s: got %s" % (rel, sha256(data)), file=sys.stderr)
            failed += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
