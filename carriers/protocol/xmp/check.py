"""Write and read back the C3L XMP tags with exiftool (apt: libimage-exiftool-perl).

Usage: check.py OUT_DIR. Generates a PNG and a PDF per sampled score, tags them, reads the tags back,
and leaves the files for the score 267 in OUT_DIR/carriers/ for viewing.
"""

import json
import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from c3l_protocols import xmp_rating  # noqa: E402

CONFIG = HERE / "c3l.config"
SAMPLES = [1, 17, 18, 52, 53, 70, 71, 267, 332, 333, 350]  # both ends, band edges, rating steps


def make_png(path):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows = b"".join(b"\x00" + bytes((x * 32 + y * 4) % 256 for x in range(8)) for y in range(8))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def make_pdf(path):
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 100] >>",
    ]
    out = b"%PDF-1.4\n"
    offsets = []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)
    path.write_bytes(out)


def exiftool(*args):
    return subprocess.run(["exiftool", "-config", str(CONFIG), *args], capture_output=True, text=True)


def main(out_dir):
    out = Path(out_dir) / "carriers"
    out.mkdir(parents=True, exist_ok=True)
    failures = 0
    for kind, make in (("png", make_png), ("pdf", make_pdf)):
        for score in SAMPLES:
            path = out / f"xmp-{score}.{kind}"
            make(path)
            band, rating = c3l.band(score), xmp_rating(score)
            done = exiftool(f"-XMP-c3l:Score={score}", f"-XMP-c3l:Band={band}", f"-XMP-xmp:Rating={rating}",
                            "-overwrite_original", str(path))
            if done.returncode != 0 or "1 image files updated" not in done.stdout:
                print(f"FAIL write {path.name}: {done.stdout} {done.stderr}")
                failures += 1
                continue
            read = exiftool("-j", "-G1", "-n", "-XMP-c3l:all", "-XMP-xmp:Rating", str(path))
            tags = json.loads(read.stdout)[0]
            got = (tags.get("XMP-c3l:Score"), tags.get("XMP-c3l:Band"), float(tags.get("XMP-xmp:Rating", -9)))
            want = (score, band, float(rating))
            if got != want:
                print(f"FAIL read {path.name}: got {got}, want {want}")
                failures += 1
            if score != 267:
                path.unlink()
    print(f"xmp: {len(SAMPLES)} scores x 2 formats, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    if shutil.which("exiftool") is None:
        sys.exit("exiftool is not installed")
    sys.exit(main(sys.argv[1]))
