"""Tests for carriers/: every pure-Python parser, proof by enumeration and machine simulator.

Only pytest and the standard library are needed. The checks that need third-party libraries or tools (http-sfv,
dnspython, extruct, exiftool, scratch-vm and so on) run in CI through scripts/check_carriers.sh.
"""

import importlib.util
import itertools
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
CARRIERS = ROOT / "carriers"
VECTORS = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_bytes().decode("utf-8"))


def load(name, relative):
    path = CARRIERS / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


proto = load("c3l_protocols", "protocol/c3l_protocols.py")
abnf_mini = load("abnf_mini", "protocol/abnf_mini.py")
procedures = load("procedures", "procedure/procedures.py")
slide_rule = load("slide_rule", "procedure/slide-rule/slide_rule.py")
volvelle = load("volvelle", "procedure/volvelle/volvelle.py")
turing = load("turing", "machine/turing/turing.py")
counter = load("counter", "machine/counter/counter.py")
lam = load("lam", "machine/lambda/lam.py")
make_sb3 = load("make_sb3", "machine/scratch/make_sb3.py")


def text_of(path):
    return Path(path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def parses(fn, *args):
    try:
        fn(*args)
        return True
    except c3l.C3LError:
        return False


# ------------------------------------------------------------------ A1 HTTP header


def test_header_examples():
    data = json.loads(text_of(CARRIERS / "protocol/http-header/examples.json"))
    for case in data["valid"]:
        assert proto.parse_header(case["value"]) == (case["score"], case["band"]), case
    for value in data["invalid"]:
        assert not parses(proto.parse_header, value), value


def test_header_every_score_round_trips():
    for score in range(1, 351):
        assert proto.parse_header(proto.format_header(score)) == (score, c3l.band(score))
        assert proto.parse_header(proto.format_header(score, with_band=False)) == (score, None)
    for score in (0, 351, -1):
        with pytest.raises(c3l.C3LError):
            proto.format_header(score)


# ------------------------------------------------------------------ A2 media type


def test_record_examples():
    example = json.loads(text_of(CARRIERS / "protocol/media-type/example.c3l"))
    assert proto.check_record(example)
    invalid = sorted((CARRIERS / "protocol/media-type/invalid").glob("*.c3l"))
    assert len(invalid) >= 6
    for path in invalid:
        assert not proto.check_record(json.loads(text_of(path))), path.name


def test_record_check_agrees_with_the_schema_examples():
    # The existing schema examples are valid or invalid by file name, with the same rules.
    for path in sorted((ROOT / "schema" / "examples").glob("*.json")):
        record = json.loads(text_of(path))
        if not isinstance(record, dict) or "dates" in record or "authors" in record:
            continue  # the standalone check does not cover dates and authors
        assert proto.check_record(record) == path.name.startswith("valid"), path.name


# ------------------------------------------------------------------ A3 URI scheme and A4 DNS TXT


def test_uri_round_trip_and_case():
    for score in range(1, 351):
        assert proto.parse_uri(proto.format_uri(score)) == score
    assert proto.parse_uri("C3L:267") == 267
    for bad in ("c3l:0", "c3l:351", "c3l:0267", "c3l:", "c3l:267/350", "c3l:267?x", "c3l:267#x", "c3l://267",
                "c3l:+7", "c3l: 7", "c3l:7 ", " c3l:7", "c3l:7\n", "http:7", "c3l:\uff17"):
        assert not parses(proto.parse_uri, bad), bad


def test_uri_replays_the_parse_vectors():
    replayed = 0
    for case in VECTORS["parse"]:
        text = case["input"]
        if not text.endswith("/350"):
            continue  # a missing or wrong denominator has no counterpart: the URI never writes one
        uri = "c3l:" + text[: -len("/350")]
        if "score" in case:
            assert proto.parse_uri(uri) == case["score"], text
        else:
            assert not parses(proto.parse_uri, uri), text
        replayed += 1
    assert replayed >= 350


def test_dns_txt_replays_the_parse_vectors():
    for case in VECTORS["parse"]:
        value = "v=C3L1; score=" + case["input"]
        if "score" in case:
            assert proto.parse_txt(value) == (case["score"], None), case["input"]
        else:
            assert not parses(proto.parse_txt, value), case["input"]


def test_dns_txt_round_trip_and_invalid_examples():
    for score in range(1, 351):
        assert proto.parse_txt(proto.format_txt(score)) == (score, None)
        assert proto.parse_txt(proto.format_txt(score, with_band=True)) == (score, c3l.band(score))
    invalid = text_of(CARRIERS / "protocol/dns-txt/invalid.txt").splitlines()
    invalid += ["v=C3L1; score=267/350 ", " v=C3L1; score=267/350", "v=C3L1; score=267/350\n"]
    assert len(invalid) >= 15
    for text in invalid:
        assert not parses(proto.parse_txt, text), text


def test_dns_zone_file_strings():
    # A stand-alone reading of the example zone; CI reads it with dnspython.
    zone = text_of(CARRIERS / "protocol/dns-txt/example.zone")
    found = {}
    for name, value in re.findall(r'^(_c3l\S*)\s+IN\s+TXT\s+"([^"]*)"', zone, re.MULTILINE):
        found[name] = proto.parse_txt(value)[0]
    assert found == {"_c3l": 267, "_c3l.one": 1, "_c3l.top": 350, "_c3l.mid": 175}


@pytest.mark.parametrize("folder, rule, candidates, parser", [
    ("uri-scheme/c3l-uri.abnf", "c3l-uri", [f"c3l:{n}" for n in range(0, 1200)] + ["C3L:7", "c3l:07", "c3l:7?", "c3l:"],
     proto.parse_uri),
    ("dns-txt/c3l-txt.abnf", "c3l-txt",
     [f"v=C3L1; score={n}/350" for n in range(0, 1200)] + ["v=C3L1; score=1/350; band=Poor", "v=c3l1; score=1/350"],
     lambda t: proto.parse_txt(t)),
])
def test_abnf_translation_agrees_with_the_parser(folder, rule, candidates, parser):
    regex = abnf_mini.to_regex(text_of(CARRIERS / "protocol" / folder), rule)
    for text in candidates:
        assert bool(regex.fullmatch(text)) == parses(parser, text), text


def test_abnf_translation_matches_exactly_the_350_scores():
    regex = abnf_mini.to_regex(text_of(CARRIERS / "protocol/uri-scheme/c3l-uri.abnf"), "c3l-uri")
    assert {n for n in range(0, 5000) if regex.fullmatch(f"c3l:{n}")} == set(range(1, 351))


# ------------------------------------------------------------------ A5 HTML, A6 feeds, A9 calendar, A10 git, A7 XMP


class _Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.name, self.prop = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name") == "c3l-score":
            self.name.append(a.get("content"))
        if tag == "meta" and a.get("property") == "c3l:score":
            self.prop.append(a.get("content"))


def test_html_meta_forms():
    parser = _Meta()
    parser.feed(text_of(CARRIERS / "protocol/html/example.html"))
    assert parser.name == ["267/350"] and parser.prop == ["267/350"]
    assert c3l.parse(parser.name[0]) == 267


def test_feed_examples_hold_valid_strings():
    ns = "{https://wptk.github.io/C3L/ns/feed}score"
    values = []
    for name in ("atom-example.xml", "rss-example.xml"):
        values += [e.text for e in ET.fromstring(text_of(CARRIERS / "protocol/feed" / name)).iter(ns)]
    assert values == ["267/350", "1/350", "350/350"]
    for value in values:
        c3l.parse(value)


def test_feed_pattern_matches_exactly_the_350_strings():
    rng = text_of(CARRIERS / "protocol/feed/c3l-feed.rng")
    pattern = re.search(r'<param name="pattern">(.*)</param>', rng).group(1)
    regex = re.compile(pattern)
    assert {f"{n}/350" for n in range(0, 2000) if regex.fullmatch(f"{n}/350")} == {c3l.serialize(s) for s in range(1, 351)}
    for bad in ("267", "0267/350", "267/351", " 267/350", "351/350"):
        assert not regex.fullmatch(bad), bad


def test_calendar_examples_and_bad_variants():
    ics = text_of(CARRIERS / "protocol/calendar/example.ics")
    vcf = text_of(CARRIERS / "protocol/calendar/example.vcf")
    assert proto.parse_ical_value(ics) == 267 and proto.parse_ical_value(vcf) == 123
    folded = ics.replace("X-C3L-SCORE:267/350", "X-C3L-SCORE:267/\n 350")
    assert proto.parse_ical_value(folded) == 267
    for bad in (ics.replace("X-C3L-SCORE:267/350", "X-C3L-SCORE:267/350\nX-C3L-SCORE:1/350"),
                ics.replace("267/350", "0/350"), ics.replace("X-C3L-SCORE:267/350\n", "")):
        assert not parses(proto.parse_ical_value, bad)


def test_trailer_parser():
    assert proto.parse_trailer("Review\n\nBody text.\n\nC3L-Score: 267/350\n") == 267
    assert proto.parse_trailer("C3L rating\n\nc3l-score: 1/350") == 1
    for bad in ("C3L-Score: 267/350", "x\n\nC3L-Score: 351/350", "x\n\nC3L-Score: 1/350\nC3L-Score: 2/350",
                "x\n\nMentions C3L-Score: 100/350 in prose", ""):
        assert not parses(proto.parse_trailer, bad), bad


def test_git_check_runs_when_git_is_installed():
    if subprocess.run([sys.executable, "-c", "import shutil,sys;sys.exit(0 if shutil.which('git') else 1)"]).returncode:
        pytest.skip("git is not installed")
    done = subprocess.run([sys.executable, "-I", str(CARRIERS / "protocol/git/check.py")], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr


def test_xmp_rating_mapping():
    values = {s: Fraction(proto.xmp_rating(s)) for s in range(1, 351)}
    assert all(Fraction(1, 2) <= v <= 5 for v in values.values())
    assert all(v.denominator in (1, 2) for v in values.values())
    assert all(values[s] <= values[s + 1] for s in range(1, 350))
    for s, v in values.items():
        assert v == max(Fraction(1, 2), c3l.half_stars(s))
    assert [proto.xmp_rating(s) for s in (1, 17, 18, 52, 53, 267, 332, 333, 350)] == [
        "0.5", "0.5", "0.5", "0.5", "1.0", "4.0", "4.5", "5.0", "5.0"]
    assert proto.xmp_rating(333) == "5.0" and proto.xmp_rating(332) == "4.5"


# ------------------------------------------------------------------ B11, B12 chance procedures


def test_dice_methods_are_exactly_uniform():
    assert procedures.dice_counts() == {s: 1 for s in range(1, 351)}
    for a, b, c in itertools.product(range(1, 11), range(1, 8), range(1, 6)):
        assert c3l.BANDS[c - 1] == c3l.band(procedures.dice_score(a, b, c))
    counts, rejected = procedures.d6_counts()
    assert counts == {s: 3 for s in range(1, 351)}
    assert rejected == 6**4 - 1050
    assert procedures.expected_d6_dice() == Fraction(864, 175)
    with pytest.raises(ValueError):
        procedures.dice_score(11, 1, 1)
    with pytest.raises(ValueError):
        procedures.d6_attempt((1, 2, 3))


def test_d6_expected_dice_by_exact_series():
    # E[dice] = 4 * sum_{k>=1} k p (1-p)^(k-1) = 4 / p, with p = 1050/1296; the partial sums converge from below.
    p = Fraction(1050, 6**4)
    partial = sum(4 * k * p * (1 - p) ** (k - 1) for k in range(1, 60))
    assert partial < procedures.expected_d6_dice() < partial + Fraction(1, 10**20)


def test_card_method_is_exactly_uniform():
    assert sorted(procedures.card_index(r, s) for r in range(13) for s in range(4)) == list(range(52))
    counts, rejected = procedures.card_counts()
    assert counts == {s: 7 for s in range(1, 351)}
    assert rejected == 52**2 - 2450
    assert procedures.expected_cards() == Fraction(2704, 1225)
    assert procedures.card_index(0, 0) == 0 and procedures.card_index(12, 3) == 51


# ------------------------------------------------------------------ B13, B14 paper tools


def test_slide_rules_geometry_and_committed_files():
    folder = CARRIERS / "procedure/slide-rule"
    for name, render, verify in ((slide_rule.LINEAR_NAME, slide_rule.render_linear, slide_rule.verify_linear),
                                 (slide_rule.CIRCULAR_NAME, slide_rule.render_circular, slide_rule.verify_circular)):
        text = render()
        assert verify(text, c3l) == []
        assert text_of(folder / name) == text, f"{name} is out of date; run python slide_rule.py"


def test_slide_rule_check_detects_a_moved_tick():
    text = slide_rule.render_linear()
    moved = text.replace('data-value="267" x1="1752"', 'data-value="267" x1="1753"')
    assert moved != text
    assert slide_rule.verify_linear(moved, c3l)


def test_volvelle_geometry_and_committed_file():
    text = volvelle.render()
    assert volvelle.verify(text, c3l) == []
    assert text_of(CARRIERS / "procedure/volvelle" / volvelle.NAME) == text, "c3l-volvelle.svg is out of date"


def test_volvelle_check_detects_a_wrong_band_sector():
    text = volvelle.render()
    swapped = text.replace('data-band="Fair" data-start="72" data-end="144"', 'data-band="Fair" data-start="72" data-end="150"')
    assert swapped != text
    assert volvelle.verify(swapped, c3l)


def test_visuals_use_only_greys():
    for path in (CARRIERS / "procedure").rglob("*.svg"):
        colours = set(re.findall(r'#[0-9a-fA-F]{6}\b', path.read_text(encoding="utf-8")))
        for colour in colours:
            r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
            assert r == g == b, (path.name, colour)


# ------------------------------------------------------------------ C15 Turing machine


def test_turing_machine_all_scores():
    text = text_of(CARRIERS / "machine/turing/c3l-band.tm")
    assert text == turing.generate(), "c3l-band.tm is out of date; run python turing.py"
    table = turing.parse_table(text)
    for score in range(1, 351):
        assert turing.run(table, str(score)) == ("accept", str(c3l.BANDS.index(c3l.band(score)) + 1)), score
    for bad in ("0", "351", "999", "1000", "00", "01", "070", "", "-5", "1.5", "3 5", "267/350"):
        assert turing.run(table, bad)[0] == "reject", bad


def test_turing_simulator_reads_the_documented_format():
    table = turing.parse_table("start a\naccept ok\nreject no\na 1 -> a 1 R\na _ -> ok 7 N  # comment\n")
    assert turing.run(table, "111") == ("accept", "7")
    assert turing.run(table, "12") == ("reject", None)
    for bad in ("start a\naccept b\n", "start a\naccept b\nreject c\na 1 -> a 1 X", "start a\naccept b\nreject c\nnonsense"):
        with pytest.raises(turing.TuringError):
            turing.parse_table(bad)


# ------------------------------------------------------------------ C16 lambda calculus


@pytest.fixture(scope="module")
def defs():
    return lam.parse_definitions(text_of(CARRIERS / "machine/lambda/c3l.lambda"))


def test_lambda_parser_and_church_numerals(defs):
    assert lam.decode_church(lam.normal_form(defs["succ"] and lam.app(defs["succ"], lam.church(41)))) == 42
    t = lam.parse_definitions("id = \\x. x\ntwo = \\f x. f (f x)\nuse = id two")
    assert lam.normal_form(t["use"]) == lam.church(2)
    with pytest.raises(ValueError):
        lam.parse_definitions("bad = \\x. y")


def test_lambda_closures_for_every_input(defs):
    for n in range(0, 401):
        want = c3l.BANDS.index(c3l.band(n)) + 1 if c3l.is_valid(n) else 0
        assert lam.decode_python_church(lam.evaluate(lam.app(defs["band"], lam.church(n)))) == want, n
        assert lam.evaluate(lam.app(defs["validate"], lam.church(n)))(True)(False) is c3l.is_valid(n), n


def test_lambda_normal_order_reduction_on_the_boundaries(defs):
    # Normal-order reduction is slow (2 million beta steps for 0..400), so the tests use every band boundary
    # and its neighbours. scripts/check_carriers.sh runs all of 0..400.
    sample = sorted({n for k in range(0, 6) for n in (70 * k - 1, 70 * k, 70 * k + 1) if n >= 0} | {2, 267, 351, 400})
    for n in sample:
        want = c3l.BANDS.index(c3l.band(n)) + 1 if c3l.is_valid(n) else 0
        assert lam.normal_form(lam.app(defs["band"], lam.church(n))) == lam.church(want), n
        want_bool = defs["true"] if c3l.is_valid(n) else defs["false"]
        assert lam.normal_form(lam.app(defs["validate"], lam.church(n))) == lam.normal_form(want_bool), n


# ------------------------------------------------------------------ C17 counter machine, C19 Scratch


def test_counter_machine_all_scores():
    text = text_of(CARRIERS / "machine/counter/c3l-band.cm")
    assert text == counter.generate(), "c3l-band.cm is out of date; run python counter.py"
    program = counter.parse_program(text)
    for score in range(0, 801):
        verdict, regs, _ = counter.run(program, {"r0": score})
        if c3l.is_valid(score):
            assert verdict == "accept" and regs["r1"] == c3l.BANDS.index(c3l.band(score)) + 1, score
        else:
            assert verdict == "reject", score


def test_counter_parser_rejects_bad_programs():
    for bad in ("start a\na: INC r0 b", "start a\na: HALT maybe", "a: HALT accept", "start a\na: HALT accept\na: HALT reject"):
        with pytest.raises(counter.CounterError):
            counter.parse_program(bad)


def test_scratch_project_structure(tmp_path):
    out = tmp_path / "c3l-band.sb3"
    make_sb3.write_sb3(out)
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        project = json.loads(z.read("project.json"))
    assert "project.json" in names and len(names) == 2
    assert out.read_bytes() == (lambda p: (make_sb3.write_sb3(p), p.read_bytes())[1])(tmp_path / "again.sb3")
    sprite = project["targets"][1]
    blocks = sprite["blocks"]
    codes = {b["mutation"]["proccode"] for b in blocks.values() if b["opcode"] in ("procedures_call", "procedures_prototype")}
    assert codes == {"band of %s"}
    assert {t["name"] for t in project["targets"][:1]} == {"Stage"}
    assert set(v[0] for v in project["targets"][0]["variables"].values()) == {"score", "result"}
    for block in blocks.values():  # every parent and next points at a real block
        for key in ("parent", "next"):
            assert block[key] is None or block[key] in blocks
