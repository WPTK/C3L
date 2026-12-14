"""Generate the site index page and the README documents table from site/versions.json.

    python scripts/build_index.py          # rewrite site/index.html and README.md
    python scripts/build_index.py --check  # exit 1 if either is out of date

site/versions.json is the one list of C3L versions. Add a version there.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wptk.github.io/C3L/"
REPO = "https://github.com/WPTK/C3L/"
BEGIN = "<!-- versions:begin -->"
END = "<!-- versions:end -->"


def repo_url(version: dict) -> str:
    return f"{REPO}{'tree' if version['tree'] else 'blob'}/main/{version['repo']}"


def index_html(versions: list[dict]) -> str:
    items = []
    for v in versions:
        href = v["site"] or repo_url(v)
        items.append(
            f'    <li><a href="{html.escape(href)}">{html.escape(v["name"])} '
            f'<span>{html.escape(v["format"])}</span></a></li>'
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>C3L</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="C3L, the 350-star rating system.">
  <meta property="og:title" content="C3L">
  <meta property="og:description" content="The 350-star rating system.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://wptk.github.io/C3L/">
  <meta property="og:image" content="https://wptk.github.io/C3L/social/c3l-social-01-wordmark-light.png">
  <meta property="og:image:width" content="2400">
  <meta property="og:image:height" content="1260">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preload" href="fonts/Arimo-Variable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="base.css">
</head>
<body class="home">
<main>
  <h1>C3L</h1>
  <ul>
{chr(10).join(items)}
  </ul>
</main>
</body>
</html>
"""


def readme_table(versions: list[dict]) -> str:
    lines = ["| Document | Format | What it is | Where |", "| --- | --- | --- | --- |"]
    for v in versions:
        where = []
        if v["site"]:
            url = v["site"] if v["site"].startswith("http") else SITE + v["site"]
            where.append(f"[Published]({url})")
        if v["repo"]:
            where.append(f"[source]({v['repo']})")
        lines.append(f"| {v['name']} | {v['format']} | {v['about']} | {' · '.join(where)} |")
    return "\n".join(lines)


def main() -> int:
    versions = json.loads((ROOT / "site" / "versions.json").read_text(encoding="utf-8"))
    index = ROOT / "site" / "index.html"
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    start, end = text.index(BEGIN) + len(BEGIN), text.index(END)
    new_readme = f"{text[:start]}\n{readme_table(versions)}\n{text[end:]}"
    new_index = index_html(versions)
    if "--check" in sys.argv[1:]:
        stale = [
            str(p.relative_to(ROOT))
            for p, new in ((index, new_index), (readme, new_readme))
            if p.read_text(encoding="utf-8") != new
        ]
        for name in stale:
            print(f"out of date: {name} (run python scripts/build_index.py)")
        return 1 if stale else 0
    index.write_text(new_index, encoding="utf-8", newline="\n")
    readme.write_text(new_readme, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
