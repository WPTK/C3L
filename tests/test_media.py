"""Tests for the media/ folders: committed artifacts are current, and the pure checks pass.

Standard library and pytest only. The real-tool checks (dot, lilypond, openscad,
units, qrencode, zbarimg, hb-shape, beef, ick, shakespeare, a browser) run in
.github/workflows/media.yml and scripts/build_media.sh.
"""

import importlib.util
import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "media"
VECTORS = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))
PARSE = VECTORS["parse"]


def load(item: str, name: str):
    path = MEDIA / item / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"media_{item.replace('-', '_')}_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def committed(item: str, name: str) -> str:
    # Compare with LF line ends, so a Windows checkout with CRLF still matches.
    return (MEDIA / item / name).read_bytes().decode("utf-8").replace("\r\n", "\n")


# ---- committed artifacts are exactly what their generators write ----

def test_table_files_are_current():
    generated = load("table", "generate").outputs()
    assert set(generated) == {"c3l-table.csv", "c3l-regex.txt"}
    for name, text in generated.items():
        assert committed("table", name) == text


def test_fsm_dot_is_current():
    assert committed("fsm", "c3l-parser.dot") == load("fsm", "generate").dot_text()


def test_html_is_current():
    assert committed("html-css", "index.html") == load("html-css", "generate").html_text()


def test_chart_svg_is_current():
    assert committed("chart", "c3l-chart.svg") == load("chart", "generate").svg_text()


def test_units_file_is_current():
    assert committed("units", "c3l.units") == load("units", "generate").units_text()


def test_qr_payloads_are_current():
    generate = load("qr", "generate")
    assert committed("qr", "payloads.txt") == "".join(generate.payload(n) + "\n" for n in generate.EXAMPLES)


def test_music_example_is_current():
    generate = load("music", "generate")
    assert committed("music", "score-267.ly") == generate.source(generate.EXAMPLE)


def test_openscad_model_is_current():
    assert committed("openscad", "slider.scad") == load("openscad", "generate").scad_text()


@pytest.mark.parametrize("name", ["band.bf", "band.spl", "band.i"])
def test_esolang_sources_are_current(name):
    assert committed("esolang", name) == load("esolang", "generate").OUTPUTS[name]()


def test_build_script_has_lf_endings_and_shebang():
    data = (ROOT / "scripts" / "build_media.sh").read_bytes()
    assert data.startswith(b"#!/usr/bin/env bash\n")
    assert b"\r" not in data


# ---- the table ----

def test_table_has_every_score_once():
    rows = committed("table", "c3l-table.csv").splitlines()
    assert rows[0] == "score,serialization,band,half_stars,quarter_stars,ten_point,hundred_point"
    assert [int(r.split(",")[0]) for r in rows[1:]] == list(range(1, 351))


def test_regex_matches_exactly_the_valid_serializations():
    pattern = re.compile(committed("table", "c3l-regex.txt").strip().replace("$", r"\Z"))
    for case in PARSE:
        assert bool(pattern.match(case["input"])) == ("error" not in case), case
    for score in range(1, 351):
        assert pattern.match(f"{score}/350")


# ---- the automaton ----

def test_automaton_agrees_with_parse_vectors_and_parser():
    walk = load("fsm", "walk")
    automaton = walk.Automaton(committed("fsm", "c3l-parser.dot"))
    for case in PARSE:
        assert automaton.accepts(case["input"]) == ("error" not in case), case
    for score in range(1, 351):
        assert automaton.accepts(f"{score}/350")
    # Every string of up to four characters over digits and the slash.
    import itertools

    for length in range(5):
        for chars in itertools.product("0123456789/", repeat=length):
            text = "".join(chars)
            try:
                c3l.parse(text)
                expected = True
            except c3l.C3LError:
                expected = False
            assert automaton.accepts(text) == expected, text


# ---- the HTML calculator ----

class _Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.attributes = []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        self.attributes += [name for name, _ in attrs]


def test_html_has_no_script():
    parser = _Tags()
    parser.feed(committed("html-css", "index.html"))
    assert "script" not in parser.tags
    assert not [a for a in parser.attributes if a.startswith("on")]
    assert parser.tags.count("option") == 351  # the prompt and 350 scores


def test_html_has_one_rule_and_one_block_per_score():
    html = committed("html-css", "index.html")
    for score in range(1, 351):
        assert f'form:has(option[value="{score}"]:checked) .r{score} {{ display: block; }}' in html
        assert f'<dl class="result r{score}">' in html
        assert f"<dd>{c3l.serialize(score)}</dd>" in html


# ---- the chart ----

def test_chart_ticks_are_where_the_scale_puts_them():
    assert load("chart", "check").main(MEDIA / "chart" / "c3l-chart.svg") == 0


# ---- the music ----

def test_every_generated_score_matches_its_band():
    generate = load("music", "generate")
    for score in range(1, 351):
        source = generate.source(score)
        index = c3l.BANDS.index(c3l.band(score))
        assert f'"{score}/350"' in source
        assert f"{generate.PITCHES[index]}1{generate.DYNAMICS[index]}" in source
        assert f'subtitle = "{c3l.band(score)}"' in source


# ---- the font's expected glyph strings (no fontTools needed) ----

def test_font_expected_glyphs_have_20_distinct_strings():
    path = MEDIA / "font" / "build.py"
    spec = importlib.util.spec_from_file_location("media_font_build", path)
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    strings = {build.expected_glyphs(score) for score in range(1, 351)}
    assert len(strings) == 20
    assert all(len(s) == 5 for s in strings)
    assert build.expected_glyphs(350) == ("star_full",) * 5
    assert build.expected_glyphs(1) == ("star_q",) + ("star_empty",) * 4
    assert build.expected_glyphs(267) == ("star_full",) * 3 + ("star_3q", "star_empty")


# ---- the esolang programs ----

def test_brainfuck_program_prints_every_band():
    bf = load("esolang", "bf")
    code = committed("esolang", "band.bf")
    for score in range(1, 351):
        assert bf.run(code, f"{score}\n") == c3l.band(score) + "\n", score


def test_intercal_and_shakespeare_sources_carry_every_band_name():
    spl = committed("esolang", "band.spl")
    for name in c3l.BANDS:
        assert f": {name}." in spl
    assert committed("esolang", "band.i").count("READ OUT") == 5
