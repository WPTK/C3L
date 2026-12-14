"""Give the generated versions the site's typeface and remove build dates.

    python scripts/apply_site_style.py SITE_DIR

Run after every version has been built into SITE_DIR. For each generated HTML page it links
SITE_DIR/doc.css, and it removes the things each tool stamps on by default that this project does
not want: the build date, and ReSpec's default Creative Commons notice (the project is MIT).
The Internet-Draft keeps its dates and IETF Trust notice, because the format requires them.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MIT = (
    '<p class="copyright">Licensed under the '
    '<a href="https://github.com/WPTK/C3L/blob/main/LICENSE">MIT License</a>.</p>'
)


def link_stylesheet(html: str, depth: int) -> str:
    link = f'<link rel="stylesheet" href="{"../" * depth}doc.css">'
    if link in html:
        return html
    if "</head>" not in html:
        raise ValueError("no </head> to attach the stylesheet to")
    return html.replace("</head>", f"{link}\n</head>", 1)


def clean_ecmarkup(html: str) -> str:
    # <h1 class=version>Draft / December 14, 2026</h1> (attribute quotes are optional)
    html = re.sub(r'<h1 class="?version"?[^>]*>.*?</h1>\s*', "", html, flags=re.S)
    # The print stylesheet puts an Ecma International copyright line in the page margins.
    return re.sub(r"content:'© Ecma International \d{4}'", "content:''", html)


def clean_respec(html: str) -> str:
    html = re.sub(r'\s*<time class="dt-published"[^>]*>.*?</time>', "", html, flags=re.S)
    return re.sub(r'<p class="copyright">.*?</p>', MIT, html, count=1, flags=re.S)


def clean_pep(html: str) -> str:
    return html


PAGES = [
    # (glob relative to the site, depth below the site root, cleaner)
    ("ecmarkup/index.html", 1, clean_ecmarkup),
    ("respec/index.html", 1, clean_respec),
    ("pep/index.html", 1, clean_pep),
    ("ietf/*.html", 1, lambda html: html),
]


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    site = Path(argv[1])
    for pattern, depth, clean in PAGES:
        pages = sorted(site.glob(pattern))
        if not pages:
            print(f"missing: {pattern}", file=sys.stderr)
            return 1
        for page in pages:
            html = page.read_text(encoding="utf-8")
            page.write_text(link_stylesheet(clean(html), depth), encoding="utf-8", newline="\n")
            print(f"styled {page.relative_to(site)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
