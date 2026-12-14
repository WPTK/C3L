"""Generate the C3L calculator: one HTML file, no script.

Usage: python media/html-css/generate.py [--check]

Writes index.html next to this file. With --check, writes nothing and exits with
1 if the committed file differs from the generated one.

How it works: a <select> holds the 350 scores. For each score there is one
hidden result block, and one CSS rule of the form
    form:has(option[value="267"]:checked) .r267 { display: grid }
shows the block for the selected score. Every number comes from the reference
implementation. Requires a browser with :has() (Chrome 105, Safari 15.4, Firefox 121).
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

STYLE = """\
:root {
  color-scheme: light dark;
  --font: "Arimo", Arial, "Helvetica Neue", Helvetica, sans-serif;
  --bg-0: #ffffff;
  --bg-1: #f4f4f5;
  --text-0: #111113;
  --text-1: #5b5b63;
  --line: #d9d9de;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg-0: #111113;
    --bg-1: #1b1b1f;
    --text-0: #f2f2f3;
    --text-1: #a3a3ad;
    --line: #34343b;
  }
}
body {
  margin: 0;
  background: var(--bg-0);
  color: var(--text-0);
  font-family: var(--font);
  font-size: 1.125rem;
  line-height: 1.5;
}
main {
  max-width: 40rem;
  margin: 0 auto;
  padding: 3rem 1.5rem 4rem;
}
h1 {
  margin: 0 0 1rem;
  font-size: 3.5rem;
  line-height: 1;
  letter-spacing: -0.04em;
}
p { margin: 0 0 1.5rem; color: var(--text-1); }
label { display: block; margin-bottom: 0.5rem; font-weight: 700; }
select {
  box-sizing: border-box;
  width: 100%;
  padding: 0.5rem;
  border: 1px solid var(--text-0);
  border-radius: 0;
  background: var(--bg-0);
  color: var(--text-0);
  font: inherit;
}
select:focus-visible { outline: 2px solid var(--text-0); outline-offset: 2px; }
.results { margin-top: 2rem; border-top: 1px solid var(--line); }
.prompt { margin: 1rem 0 0; }
.result { display: none; margin: 0; }
.result div {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 0.25rem;
  border-bottom: 1px solid var(--line);
}
.result dt { color: var(--text-1); }
.result dd { margin: 0; font-weight: 700; text-align: right; }
form:has(option[value]:not([value=""]):checked) .prompt { display: none; }
"""


def result_block(score: int) -> str:
    name = c3l.band(score)
    low, high = c3l.band_range(name)
    rows = (
        ("Score", c3l.serialize(score)),
        ("Band", f"{name}, {low} to {high}"),
        ("Half stars", f"{c3l.to_fixed(c3l.half_stars(score), 1)} of 5"),
        ("Quarter stars", f"{c3l.to_fixed(c3l.quarter_stars(score), 2)} of 5"),
        ("10-point", f"{c3l.to_fixed(c3l.ten_point(score), 1)} of 10"),
        ("100-point", f"{c3l.hundred_point(score)} of 100"),
    )
    body = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    return f'    <dl class="result r{score}">{body}</dl>'


def html_text() -> str:
    rules = [
        f'form:has(option[value="{n}"]:checked) .r{n} {{ display: block; }}'
        for n in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1)
    ]
    groups = []
    for name in c3l.BANDS:
        low, high = c3l.band_range(name)
        options = "".join(f'<option value="{n}">{n}</option>' for n in range(low, high + 1))
        groups.append(f'      <optgroup label="{name}, {low} to {high}">{options}</optgroup>')
    results = "\n".join(result_block(n) for n in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1))
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8">\n'
        "  <title>C3L calculator</title>\n"
        '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '  <meta name="description" content="Pick a C3L score and read its band and star values. HTML and CSS only.">\n'
        '  <link rel="stylesheet" href="../../base.css">\n'
        "  <style>\n" + STYLE + "\n".join(rules) + "\n  </style>\n"
        "</head>\n"
        "<body>\n"
        "<main>\n"
        "  <h1>C3L</h1>\n"
        "  <p>Pick a score from 1 to 350. The band and the star values appear below. This page has no script.</p>\n"
        "  <form>\n"
        '    <label for="score">Score out of 350</label>\n'
        '    <select id="score" name="score">\n'
        '      <option value="">Choose a score</option>\n' + "\n".join(groups) + "\n"
        "    </select>\n"
        '    <div class="results" aria-live="polite">\n'
        '    <p class="prompt">No score chosen.</p>\n' + results + "\n"
        "    </div>\n"
        "  </form>\n"
        "</main>\n"
        "</body>\n"
        "</html>\n"
    )


def main(argv: list[str]) -> int:
    text = html_text()
    path = HERE / "index.html"
    if "--check" in argv:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current is None or current.replace("\r\n", "\n") != text:
            print("index.html is out of date", file=sys.stderr)
            return 1
        return 0
    path.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
