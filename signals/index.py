"""Write OUT_DIR/signals/index.html, a plain list with one line per item.

python -m signals.index OUT_DIR
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

ITEMS = [
    ("roman", "Roman numerals, over CCCL"),
    ("numerals", "Babylonian, Egyptian, Mayan, counting rod, Greek and Suzhou numerals"),
    ("braille", "Unified English Braille, as Unicode patterns and an SVG of raised dots"),
    ("morse", "International Morse code, as text, timing units and a WAV"),
    ("dtmf", "DTMF telephone tones, as keys and a WAV"),
    ("punchcard", "IBM 80-column card, Hollerith code"),
    ("papertape", "Five-level ITA2 paper tape"),
    ("barcode", "Code 128, PDF417, Data Matrix and Aztec barcodes"),
    ("semaphore", "Flag semaphore and International Code of Signals numeral pennants"),
    ("sevensegment", "Seven-segment display and 5x7 dot matrix"),
    ("midi", "Standard MIDI File, one note per character and one for the band"),
    ("tapcode", "Tap code, as text and WAV clicks"),
]


def build(out: Path) -> str:
    rows = []
    for name, description in ITEMS:
        folder = out / "signals" / name
        files = sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []
        links = " ".join(f'<a href="{html.escape(name)}/{html.escape(f)}">{html.escape(f)}</a>' for f in files)
        rows.append(f"<li><strong>{html.escape(name)}</strong>: {html.escape(description)}. {links}</li>")
    items = "\n".join(rows)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>C3L in signalling systems</title>
<link rel="stylesheet" href="../base.css">
</head>
<body>
<main>
<h1>C3L in signalling systems</h1>
<p>The score 267, serialized as 267/350, in each system. Every item round-trips all 350 scores.</p>
<ul>
{items}
</ul>
</main>
</body>
</html>
"""


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1])
    (out / "signals").mkdir(parents=True, exist_ok=True)
    (out / "signals" / "index.html").write_bytes(build(out).encode("utf-8"))


if __name__ == "__main__":
    main()
