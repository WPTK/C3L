"""Write a specimen HTML page for the C3L star font.

Usage: python media/font/specimen.py OUT.html

The page loads c3l-stars.ttf from the same folder and shows serializations set
in the font next to the plain text. Ligatures are on by default in browsers; the
page also names the feature explicitly. Author: WPTK. License: MIT.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

SAMPLES = (1, 18, 35, 70, 105, 140, 175, 210, 245, 267, 280, 315, 332, 350)


def page() -> str:
    rows = "\n".join(
        f'    <tr><td class="plain">{c3l.serialize(n)}</td><td class="stars">{c3l.serialize(n)}</td>'
        f"<td>{c3l.to_fixed(c3l.quarter_stars(n), 2)}</td></tr>"
        for n in SAMPLES
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>C3L Stars specimen</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    @font-face {{ font-family: "C3L Stars"; src: url("c3l-stars.ttf") format("truetype"); }}
    body {{ margin: 0; background: #fff; color: #111; font-family: Arimo, Arial, Helvetica, sans-serif; font-size: 18px; line-height: 1.5; }}
    main {{ max-width: 44rem; margin: 0 auto; padding: 3rem 1.5rem; }}
    h1 {{ font-size: 3rem; margin: 0 0 1rem; letter-spacing: -0.04em; }}
    p {{ color: #5b5b63; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ text-align: left; padding: 0.5rem 0.25rem; border-bottom: 1px solid #d9d9de; font-weight: 400; }}
    th {{ font-weight: 700; }}
    .stars {{ font-family: "C3L Stars", sans-serif; font-size: 2rem; font-feature-settings: "liga" 1; line-height: 1.2; }}
  </style>
</head>
<body>
<main>
  <h1>C3L Stars</h1>
  <p>Each score is set in the font as plain text. The ligature feature replaces "N/350" with five stars, to the nearest quarter star. MIT license, WPTK.</p>
  <table>
    <tr><th>Text</th><th>In the font</th><th>Quarter stars</th></tr>
{rows}
  </table>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    Path(sys.argv[1]).write_bytes(page().encode("utf-8"))
