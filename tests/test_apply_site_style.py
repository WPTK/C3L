"""The post-build step that restyles generated pages and strips build dates."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("apply_site_style", ROOT / "scripts" / "apply_site_style.py")
style = importlib.util.module_from_spec(spec)
spec.loader.exec_module(style)


def test_link_is_added_once():
    html = "<html><head><title>x</title></head><body></body></html>"
    once = style.link_stylesheet(html, 1)
    assert '<link rel="stylesheet" href="../doc.css">\n</head>' in once
    assert style.link_stylesheet(once, 1) == once


def test_ecmarkup_date_line_is_removed():
    html = '<h1 class="version">Draft / December 14, 2026</h1><h1 class="title">C3L</h1>'
    assert style.clean_ecmarkup(html) == '<h1 class="title">C3L</h1>'
    minified = "<style>@page :left{@bottom-right{content:'© Ecma International 2026'}}</style>"         "<h1 class=version>Draft / December 14, 2026</h1><h1 class=title>C3L</h1>"
    out = style.clean_ecmarkup(minified)
    assert "2026" not in out and "Ecma" not in out and out.endswith("<h1 class=title>C3L</h1>")


def test_respec_date_and_default_licence_are_replaced():
    html = (
        '<p id="w3c-state">Unofficial Draft <time class="dt-published" datetime="2026-12-14">'
        "14 December 2026</time></p>"
        '<p class="copyright">Copyright © 2026 the document editors/authors. Text is available '
        "under the Creative Commons Attribution 4.0 International Public License.</p>"
    )
    out = style.clean_respec(html)
    assert "2026" not in out and "Creative Commons" not in out
    assert "MIT License" in out and "Unofficial Draft</p>" in out


def test_whole_site(tmp_path):
    for name in ("ecmarkup/index.html", "respec/index.html", "pep/index.html", "ietf/draft.html"):
        page = tmp_path / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("<html><head></head><body></body></html>", encoding="utf-8")
    assert style.main(["x", str(tmp_path)]) == 0
    assert "../doc.css" in (tmp_path / "ietf" / "draft.html").read_text(encoding="utf-8")
    (tmp_path / "pep" / "index.html").unlink()
    assert style.main(["x", str(tmp_path)]) == 1
