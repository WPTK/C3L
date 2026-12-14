"""Build the social sharing images in site/social/.

    python scripts/build_social.py

Each image is 1200 x 630 CSS pixels, rendered at 2x (2400 x 1260 PNG). Every number on them comes
from the reference implementation, paper/stats.json or site/versions.json. Needs Playwright with
Chromium; it is not part of the test suite.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import c3l  # noqa: E402

OUT = ROOT / "site" / "social"
FONTS = (ROOT / "site" / "fonts").as_uri()
SCORE = 267
W, H = 1200, 630

CSS = f"""
@font-face {{ font-family: Arimo; src: url("{FONTS}/Arimo-Variable.woff2") format("woff2"); font-weight: 400 700; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {W}px; height: {H}px; }}
body {{ font-family: Arimo, Arial, sans-serif; background: var(--bg); color: var(--fg);
       padding: 64px 72px; display: flex; flex-direction: column; justify-content: space-between;
       -webkit-font-smoothing: antialiased; overflow: hidden; }}
body.light {{ --bg: #FFFFFF; --fg: #111113; --mute: #6B6B73; --line: #D9D9DE; --soft: #F1F1F3; }}
body.dark {{ --bg: #111113; --fg: #F2F2F3; --mute: #9A9AA4; --line: #3A3A42; --soft: #1D1D21; }}
.top, .foot {{ display: flex; justify-content: space-between; align-items: baseline;
              font-size: 26px; color: var(--mute); letter-spacing: 0.01em; }}
.top b, .foot b {{ color: var(--fg); font-weight: 700; }}
.huge {{ font-weight: 700; letter-spacing: -0.05em; line-height: 0.86; }}
.mute {{ color: var(--mute); }}
.tnum {{ font-variant-numeric: tabular-nums; }}
"""

TOP = '<div class="top"><b>C3L</b><span>The 350-star rating system</span></div>'
FOOT = '<div class="foot"><span>wptk.org</span><span>{right}</span></div>'


def page(theme: str, middle: str, foot_right: str = "", top: str = TOP, extra_css: str = "") -> str:
    return (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}{extra_css}</style></head>'
        f'<body class="{theme}">{top}{middle}{FOOT.format(right=foot_right)}</body></html>'
    )


def ruler(score: int | None, height: int = 120, labels: bool = True) -> str:
    """A 350-tick ruler: a tick per score, taller every 10, band separators every 70."""
    width = W - 144
    step = width / c3l.MAX_SCORE
    ticks = []
    for s in range(1, c3l.MAX_SCORE + 1):
        x = (s - 0.5) * step
        tall = 34 if s % 70 == 0 else 22 if s % 10 == 0 else 11
        ticks.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{height - tall}" y2="{height}" stroke="var(--fg)" stroke-width="1.4"/>')
    parts = [f'<svg width="{width}" height="{height + (44 if labels else 0)}" viewBox="0 0 {width} {height + (44 if labels else 0)}">']
    parts += ticks
    if labels:
        for i, name in enumerate(c3l.BANDS):
            low, high = c3l.band_range(name)
            x = ((low + high) / 2 - 0.5) * step
            parts.append(f'<text x="{x:.1f}" y="{height + 36}" text-anchor="middle" font-size="22" fill="var(--mute)" font-family="Arimo">{name}</text>')
    if score is not None:
        x = (score - 0.5) * step
        parts.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="0" y2="{height}" stroke="var(--fg)" stroke-width="5"/>')
        parts.append(f'<circle cx="{x:.2f}" cy="7" r="7" fill="var(--fg)"/>')
    parts.append("</svg>")
    return "".join(parts)


def stars(value, size: int = 150) -> str:
    """Five stars filled to a value in quarter steps."""
    path = "M50 4 L61.8 37.8 L97.6 38.5 L69 60.1 L79.4 94.5 L50 74 L20.6 94.5 L31 60.1 L2.4 38.5 L38.2 37.8 Z"
    out = []
    for i in range(5):
        fill = max(0.0, min(1.0, float(value) - i))
        out.append(
            f'<svg width="{size}" height="{size}" viewBox="0 0 100 100">'
            f'<defs><clipPath id="c{i}"><rect x="0" y="0" width="{fill * 100:.0f}" height="100"/></clipPath></defs>'
            f'<path d="{path}" fill="var(--soft)" stroke="var(--fg)" stroke-width="2.5"/>'
            f'<path d="{path}" fill="var(--fg)" clip-path="url(#c{i})"/></svg>'
        )
    return f'<div style="display:flex;gap:18px">{"".join(out)}</div>'


def cards() -> dict[str, str]:
    band = c3l.band(SCORE)
    low, high = c3l.band_range(band)
    serial = c3l.serialize(SCORE)
    five = c3l.to_fixed(c3l.to_scale(SCORE, 5), 2)
    ten = c3l.to_fixed(c3l.to_scale(SCORE, 10), 2)
    hundred = c3l.to_fixed(c3l.to_scale(SCORE, 100), 2)
    quarter = c3l.to_fixed(c3l.quarter_stars(SCORE), 2)
    stats = json.loads((ROOT / "paper" / "stats.json").read_text(encoding="utf-8"))
    versions = json.loads((ROOT / "site" / "versions.json").read_text(encoding="utf-8"))
    out: dict[str, str] = {}

    # 1 and 2: the wordmark
    for theme in ("light", "dark"):
        out[f"wordmark-{theme}"] = page(
            theme,
            '<div class="huge" style="font-size:400px;margin-left:-14px">C3L</div>',
            "350 = CCCL",
            top='<div class="top"><span>The 350-star rating system</span><span></span></div>',
        )

    # 3: one score on the ruler
    out["score"] = page(
        "light",
        f'<div><div style="display:flex;align-items:baseline;gap:28px">'
        f'<div class="huge tnum" style="font-size:250px;margin-left:-8px">{serial}</div>'
        f'<div style="font-size:44px" class="mute">{band}</div></div>'
        f'<div style="margin-top:34px">{ruler(SCORE, 84)}</div></div>',
        f"{band}: {low} to {high}",
    )

    # 4: the five bands
    cells = "".join(
        f'<div style="flex:1;border-left:2px solid var(--fg);padding:0 0 0 18px">'
        f'<div style="font-size:40px;font-weight:700;letter-spacing:-0.02em">{name}</div>'
        f'<div class="mute tnum" style="font-size:29px;margin-top:10px">{c3l.band_range(name)[0]} to {c3l.band_range(name)[1]}</div></div>'
        for name in c3l.BANDS
    )
    out["bands"] = page(
        "light",
        f'<div><div style="display:flex;gap:0">{cells}</div><div style="margin-top:56px">{ruler(None, 96, labels=False)}</div></div>',
        "Five bands of 70",
    )

    # 5: conversions
    rows = "".join(
        f'<div style="display:flex;justify-content:space-between;align-items:baseline;border-top:1px solid var(--line);padding:15px 0">'
        f'<span class="mute" style="font-size:32px">{label}</span><span class="tnum" style="font-size:50px;font-weight:700">{value}</span></div>'
        for label, value in (("5-star", five), ("10-point", ten), ("100-point", hundred), ("Quarter-stars", quarter))
    )
    out["conversion"] = page(
        "dark",
        f'<div style="display:flex;gap:72px;align-items:center">'
        f'<div class="huge tnum" style="font-size:190px;flex:none">{serial}</div>'
        f'<div style="flex:1;border-bottom:1px solid var(--line)">{rows}</div></div>',
        "Round half up",
    )

    # 6: stars
    out["stars"] = page(
        "light",
        f'<div>{stars(c3l.quarter_stars(SCORE))}'
        f'<div style="display:flex;align-items:baseline;gap:26px;margin-top:44px">'
        f'<span class="huge tnum" style="font-size:150px">{serial}</span>'
        f'<span class="mute" style="font-size:40px">shows as {quarter} stars</span></div></div>',
        "350 points, 20 quarter-star steps",
    )

    # 7: the name
    roman = "CCLXVII"
    out["roman"] = page(
        "dark",
        f'<div><div class="huge" style="font-size:146px;letter-spacing:-0.03em;white-space:nowrap">{roman}<span class="mute">/</span>CCCL</div>'
        f'<div class="mute" style="font-size:38px;margin-top:36px">350 in Roman numerals is CCCL: three Cs and an L.</div></div>',
        serial,
    )

    # 8: the real ratings
    peak = max(b["count"] for b in stats["histogram"])
    bar_w = (W - 144) / len(stats["histogram"])
    bars = "".join(
        f'<rect x="{i * bar_w + 2:.1f}" y="{250 - 250 * b["count"] / peak:.1f}" width="{bar_w - 4:.1f}" '
        f'height="{max(1.5, 250 * b["count"] / peak):.1f}" fill="var(--fg)"/>'
        for i, b in enumerate(stats["histogram"])
    )
    out["ratings"] = page(
        "light",
        f'<div><div style="display:flex;align-items:baseline;gap:22px;margin-bottom:26px">'
        f'<span class="huge tnum" style="font-size:120px">{stats["count_rated"]}</span>'
        f'<span style="font-size:40px">books, each rated out of 350</span></div>'
        f'<svg width="{W - 144}" height="252" viewBox="0 0 {W - 144} 252">{bars}'
        f'<line x1="0" x2="{W - 144}" y1="251" y2="251" stroke="var(--fg)" stroke-width="2"/></svg></div>',
        f'Mean {stats["mean"]}, median {stats["median"]}',
        extra_css="",
    )

    # 9: every version
    names = []
    for v in versions:
        if v["format"] not in names and v["format"] != "wptk.org":
            names.append(v["format"])
    wall = " ".join(f'<span style="white-space:nowrap">{n} ·</span>' for n in names[:-1]) + f' <span style="white-space:nowrap">{names[-1]}</span>'
    out["versions"] = page(
        "light",
        f'<div><div style="display:flex;align-items:baseline;gap:22px;margin-bottom:16px">'
        f'<span class="huge tnum" style="font-size:104px">{len(versions)}</span>'
        f'<span style="font-size:36px">versions of one rating scale</span></div>'
        f'<div class="mute" style="font-size:16.7px;line-height:1.48">{wall}</div></div>',
        "wptk.github.io/C3L",
    )
    return out


def main() -> int:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    work = OUT / "_html"
    work.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        tab = ctx.new_page()
        for number, (name, html) in enumerate(cards().items(), start=1):
            src = work / f"{name}.html"
            src.write_text(html, encoding="utf-8")
            tab.goto(src.as_uri())
            tab.evaluate("document.fonts.ready")
            tab.wait_for_timeout(150)
            target = OUT / f"c3l-social-{number:02d}-{name}.png"
            tab.screenshot(path=str(target))
            print(target.relative_to(ROOT))
        browser.close()
    for f in work.iterdir():
        f.unlink()
    work.rmdir()
    return 0


if __name__ == "__main__":
    sys.exit(main())
