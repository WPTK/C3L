"""Code 128, PDF417, Data Matrix and Aztec Code barcodes of the serialization.

The barcodes are made by the zint command line program (apt package zint) and
read back by independent decoders: zbarimg (apt package zbar-tools) for Code
128, zxing-cpp (pip package zxing-cpp, with pillow) for all four, and dmtxread
(apt package dmtx-utils) for Data Matrix. The data is exactly the serialization,
"N/350", with no check digit: the symbologies carry their own error detection.
Nothing here is pure Python, so the pytest suite does not run it; the build
script and the signals workflow do.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from signals.common import SCORES, DecodeError, parse_text, text

# name -> (zint symbology number, zxing-cpp format name)
SYMBOLOGIES = {
    "code128": (20, "Code128"),
    "pdf417": (55, "PDF417"),
    "datamatrix": (71, "DataMatrix"),
    "aztec": (92, "Aztec"),
}


def make_png(score: int, name: str, path: Path) -> None:
    number = SYMBOLOGIES[name][0]
    subprocess.run(
        ["zint", "-b", str(number), "--scale=4", "-w", "10", "--vwhitesp=10", "-o", str(path), "-d", text(score)],
        check=True, capture_output=True,
    )


def decode_zbar(path: Path) -> int:
    out = subprocess.run(["zbarimg", "--raw", "-q", str(path)], check=True, capture_output=True, text=True).stdout
    return parse_text(out.rstrip("\n"))


def decode_dmtx(path: Path) -> int:
    out = subprocess.run(["dmtxread", str(path)], check=True, capture_output=True, text=True).stdout
    return parse_text(out)


def decode_zxing(path: Path, name: str) -> int:
    import zxingcpp
    from PIL import Image

    results = zxingcpp.read_barcodes(Image.open(path))
    if len(results) != 1:
        raise DecodeError(f"{len(results)} barcodes found")
    if results[0].format.name != SYMBOLOGIES[name][1]:
        raise DecodeError(f"unexpected format {results[0].format.name}")
    return parse_text(results[0].text)


def text_artifacts(score: int) -> dict[str, str]:
    return {}


def binary_artifacts(score: int) -> dict[str, bytes]:
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in SYMBOLOGIES:
            path = Path(tmp) / f"{name}.png"
            make_png(score, name, path)
            out[f"{score}.{name}.png"] = path.read_bytes()
    return out


def verify() -> int:
    have_dmtx = shutil.which("dmtxread") is not None
    done = 0
    with tempfile.TemporaryDirectory() as tmp:
        for score in SCORES:
            for name in SYMBOLOGIES:
                path = Path(tmp) / f"{name}.png"
                make_png(score, name, path)
                assert decode_zxing(path, name) == score, (name, score)
                if name == "code128":
                    assert decode_zbar(path) == score, (name, score)
                if name == "datamatrix" and have_dmtx:
                    assert decode_dmtx(path) == score, (name, score)
            done += 1
    return done
