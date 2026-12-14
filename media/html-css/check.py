"""Check the HTML calculator in a real browser with Playwright.

Usage: python media/html-css/check.py [--all] [--channel NAME]

Needs: pip install playwright, and a Chromium-based browser. --channel names the
installed browser (default "chrome", which is on GitHub-hosted Ubuntu runners;
use "msedge" on Windows). Loads the page from disk, selects scores, and compares
the visible text with the reference implementation. Samples every band boundary
and a spread of other scores; --all checks all 350.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

SAMPLE = sorted(
    {1, 2, 35, 69, 70, 71, 72, 139, 140, 141, 142, 175, 209, 210, 211, 212, 267, 279, 280, 281, 282, 349, 350}
)


def expected(score: int) -> dict[str, str]:
    name = c3l.band(score)
    low, high = c3l.band_range(name)
    return {
        "Score": c3l.serialize(score),
        "Band": f"{name}, {low} to {high}",
        "Half stars": f"{c3l.to_fixed(c3l.half_stars(score), 1)} of 5",
        "Quarter stars": f"{c3l.to_fixed(c3l.quarter_stars(score), 2)} of 5",
        "10-point": f"{c3l.to_fixed(c3l.ten_point(score), 1)} of 10",
        "100-point": f"{c3l.hundred_point(score)} of 100",
    }


def main(argv: list[str]) -> int:
    from playwright.sync_api import sync_playwright

    channel = argv[argv.index("--channel") + 1] if "--channel" in argv else "chrome"
    scores = range(1, 351) if "--all" in argv else SAMPLE
    page_url = (HERE / "index.html").as_uri()
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=channel)
        page = browser.new_page()
        page.goto(page_url)
        if page.locator("script").count() != 0:
            problems.append("page has a script element")
        if page.locator("[onclick], [onchange], [onsubmit], [oninput]").count() != 0:
            problems.append("page has an inline event handler")
        if page.locator(".result:visible").count() != 0 or not page.locator(".prompt").is_visible():
            problems.append("initial state should show only the prompt")
        for score in scores:
            page.select_option("#score", str(score))
            visible = page.locator(".result:visible")
            if visible.count() != 1:
                problems.append(f"{score}: {visible.count()} result blocks visible")
                continue
            if page.locator(".prompt").is_visible():
                problems.append(f"{score}: prompt still visible")
            rows = {
                row.locator("dt").inner_text(): row.locator("dd").inner_text()
                for row in visible.locator("div").all()
            }
            if rows != expected(score):
                problems.append(f"{score}: got {rows}, expected {expected(score)}")
        browser.close()
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"html-css: {len(list(scores))} scores checked in a browser, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
