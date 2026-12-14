"""Check lang/: the constants written in each language's source equal what c3l says.

Pure text checks with regular expressions, no tool from lang/ is needed. The tools run in
scripts/check_config_languages.sh and .github/workflows/config-languages.yml.
"""

import importlib.util
import json
import re
from pathlib import Path

import pytest

import c3l

ROOT = Path(__file__).resolve().parent.parent
LANG = ROOT / "lang"

CANONICAL_PATTERN = r"^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$"

LANGUAGES = [
    "smithy", "cue", "pkl", "rego", "linkml", "typespec",
    "nickel", "kcl", "jsonnet", "cel", "schematron", "frictionless",
]
# The languages with a generated testdata.json.
WITH_TESTDATA = ["cue", "pkl", "rego", "nickel", "kcl", "jsonnet", "cel"]
# The languages that spell out the serialization pattern as a regular expression.
WITH_PATTERN = {
    "smithy": ["c3l.smithy"],
    "cue": ["c3l.cue"],
    "pkl": ["c3l.pkl"],
    "rego": ["c3l.rego"],
    "linkml": ["c3l.yaml"],
    "typespec": ["main.tsp"],
    "nickel": ["c3l.ncl"],
    "kcl": ["c3l.k"],
    "cel": ["expressions/serialized.cel", "expressions/parse.cel"],
    "frictionless": ["c3l.schema.json"],
}
# (file, regex with two groups: lowest and highest score) for each place a language states the bounds.
BOUNDS = {
    "smithy": ("c3l.smithy", r"@range\(min: (\d+), max: (\d+)\)"),
    "cue": ("c3l.cue", r"#Score: int & >=(\d+) & <=(\d+)"),
    "pkl": ("c3l.pkl", r"typealias Score = Int\(this >= (\d+) && this <= (\d+)\)"),
    "rego": ("c3l.rego", r"min_score := (\d+)\s+max_score := (\d+)"),
    "linkml": ("c3l.yaml", r"Score:\n    typeof: integer\n(?:    description: [^\n]*\n)?    minimum_value: (\d+)\n    maximum_value: (\d+)"),
    "typespec": ("main.tsp", r"@minValue\((\d+)\)\s+@maxValue\((\d+)\)\s+scalar Score"),
    "nickel": ("c3l.ncl", r"min_score = (\d+),\s+max_score = (\d+),"),
    "kcl": ("c3l.k", r"MIN_SCORE: int = (\d+)\s+MAX_SCORE: int = (\d+)"),
    "jsonnet": ("c3l.libsonnet", r"local minScore = (\d+);\s+local maxScore = (\d+);"),
    "cel": ("expressions/valid.cel", r"x >= (\d+) && x <= (\d+)"),
    "schematron": ("c3l.sch", r"number\(\.\) &gt;= (\d+) and number\(\.\) &lt;= (\d+)"),
    "frictionless": ("c3l.schema.json", r'"minimum": (\d+), "maximum": (\d+)'),
}
# (file, regex with three groups: band name, lowest and highest score) for languages that list the bands.
BAND_ROWS = {
    "cue": ("c3l.cue", r'\{band: "(\w+)", min: (\d+), max: (\d+)\}'),
    "pkl": ("c3l.pkl", r'new BandRange \{ name = "(\w+)"; min = (\d+); max = (\d+) \}'),
    "nickel": ("c3l.ncl", r'\{ name = "(\w+)", min = (\d+), max = (\d+) \}'),
    "kcl": ("c3l.k", r'\{name = "(\w+)", min = (\d+), max = (\d+)\}'),
    "jsonnet": ("c3l.libsonnet", r"\{ name: '(\w+)', min: (\d+), max: (\d+) \}"),
    "linkml": (
        "c3l.yaml",
        r"equals_string: (\w+)\n\s+postconditions:\n\s+slot_conditions:\n\s+score:\n"
        r"\s+minimum_value: (\d+)\n\s+maximum_value: (\d+)",
    ),
    "schematron": (
        "c3l.sch",
        r"\(\. = '(\w+)' and \.\./c3l:score &gt;= (\d+) and \.\./c3l:score &lt;= (\d+)\)",
    ),
}
# Languages that write only the band names, in order, in a list or an enum.
BAND_NAMES = {
    "smithy": ("c3l.smithy", r'(?:POOR|FAIR|AVERAGE|GOOD|EXCELLENT) = "(\w+)"'),
    "rego": ("c3l.rego", r'bands := \[([^\]]*)\]'),
    "typespec": ("main.tsp", r"enum Band \{([^}]*)\}"),
    "frictionless": ("c3l.schema.json", r'"enum": \[([^\]]*)\]'),
}


def source(language: str, name: str) -> str:
    return (LANG / language / name).read_text(encoding="utf-8").replace("\r\n", "\n")


def _load_generator():
    path = ROOT / "scripts" / "vectors_for_lang.py"
    spec = importlib.util.spec_from_file_location("vectors_for_lang", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- the numbers come from c3l ---------------------------------------------------------------

def test_canonical_pattern_matches_exactly_what_c3l_parses():
    pattern = re.compile(CANONICAL_PATTERN)
    vectors = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_bytes().decode("utf-8"))
    assert len(vectors["parse"]) > 400
    for case in vectors["parse"]:
        # fullmatch with an explicit end test: Python's $ also matches before a final newline.
        text = case["input"]
        matched = bool(pattern.match(text)) and not text.endswith("\n")
        assert matched == ("score" in case), text
    assert c3l.MIN_SCORE == 1 and c3l.MAX_SCORE == 350 and c3l.BAND_WIDTH == 70


@pytest.mark.parametrize("language", sorted(BOUNDS))
def test_bounds(language):
    name, regex = BOUNDS[language]
    found = re.findall(regex, source(language, name))
    assert found, f"{language}: bounds not found in {name}"
    for low, high in found:
        assert (int(low), int(high)) == (c3l.MIN_SCORE, c3l.MAX_SCORE)


@pytest.mark.parametrize("language", sorted(WITH_PATTERN))
def test_serialization_pattern(language):
    for name in WITH_PATTERN[language]:
        text = source(language, name)
        # A pattern found in JSON or CEL is the same text, with no extra escaping.
        assert CANONICAL_PATTERN in text, f"{language}: {name} does not hold the canonical pattern"
        # No other pattern that ends in /350$ is written there.
        assert text.count("/350$") == text.count(CANONICAL_PATTERN), f"{language}: {name}"


@pytest.mark.parametrize("language", sorted(BAND_ROWS))
def test_band_ranges(language):
    name, regex = BAND_ROWS[language]
    found = [(n, int(low), int(high)) for n, low, high in re.findall(regex, source(language, name))]
    expected = [(band, *c3l.band_range(band)) for band in c3l.BANDS]
    assert found == expected


@pytest.mark.parametrize("language", sorted(BAND_NAMES))
def test_band_names(language):
    name, regex = BAND_NAMES[language]
    text = source(language, name)
    if language == "smithy":
        names = re.findall(regex, text)
    else:
        names = re.findall(r"[A-Za-z]+", re.search(regex, text).group(1))
    assert names == list(c3l.BANDS)


def test_rego_band_width():
    assert re.search(r"band_width := (\d+)", source("rego", "c3l.rego")).group(1) == str(c3l.BAND_WIDTH)


def test_cel_band_thresholds():
    text = source("cel", "expressions/band.cel")
    assert [int(n) for n in re.findall(r"x <= (\d+) \?", text)] == [
        c3l.band_range(band)[1] for band in c3l.BANDS[:-1]
    ]
    assert re.findall(r'"(\w+)"', text) == list(c3l.BANDS)


def test_rounding_formula_is_half_up_integer_arithmetic():
    sources = {
        "pkl": (source("pkl", "c3l.pkl"), r"\(2 \* a \+ b\) ~/ \(2 \* b\)"),
        "nickel": (source("nickel", "c3l.ncl"), r"floor \(\(2 \* a \+ b\) / \(2 \* b\)\)"),
        "kcl": (source("kcl", "c3l.k"), r"\(2 \* a \+ b\) // \(2 \* b\)"),
        "rego": (source("rego", "c3l.rego"), r"idiv\(\(2 \* a\) \+ b, 2 \* b\)"),
        "jsonnet": (source("jsonnet", "c3l.libsonnet"), r"idiv\(2 \* a \+ b, 2 \* b\)"),
        "cue": (source("cue", "c3l.cue"), r"div\(2\*a\+b, 2\*b\)"),
    }
    for language, (text, regex) in sources.items():
        assert re.search(regex, text), language
    assert c3l.round_half_up(__import__("fractions").Fraction(5, 2)) == 3


# ---- generated data and examples ------------------------------------------------------------------

def test_testdata_is_current():
    generator = _load_generator()
    assert sorted(generator.SECTIONS) == sorted(WITH_TESTDATA)
    for language in WITH_TESTDATA:
        committed = generator.path_for(language).read_bytes().decode("utf-8").replace("\r\n", "\n")
        assert committed == generator.generate(language), language


def test_testdata_cases_agree_with_c3l():
    for language in WITH_TESTDATA:
        data = json.loads((LANG / language / "testdata.json").read_text(encoding="utf-8"))
        for case in data["validate"]:
            assert c3l.is_valid(case["input"]) == case["valid"]
        for case in data["band"]:
            assert c3l.band(case["score"]) == case["band"]
        for case in data["parse"]:
            if case.get("error"):
                with pytest.raises(c3l.C3LError):
                    c3l.parse(case["input"])
            else:
                assert c3l.parse(case["input"]) == case["score"]
        for case in data.get("serialize", []):
            if not case.get("error"):
                assert c3l.serialize(case["score"]) == case["text"]
        for case in data.get("aggregate", []):
            if not case.get("error"):
                assert c3l.aggregate(case["scores"]) == case["score"]
        for case in data.get("rounded", []):
            score = case["score"]
            assert c3l.to_fixed(c3l.half_stars(score), 1) == case["half_stars"]
            assert c3l.to_fixed(c3l.quarter_stars(score), 2) == case["quarter_stars"]
            assert c3l.to_fixed(c3l.ten_point(score), 1) == case["ten_point"]
            assert str(c3l.hundred_point(score)) == case["hundred_point"]


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_example_is_in_the_readme(language):
    folder = LANG / language
    readme = (folder / "README.md").read_text(encoding="utf-8")
    assert "WPTK" in readme and "MIT" in readme
    examples = sorted(p for p in (folder / "examples").glob("*") if p.is_file()) if (folder / "examples").is_dir() else []
    for path in examples:
        assert f"examples/{path.name}" in readme, f"{language}: {path.name} is not listed in the README"
        assert path.name.startswith(("valid-", "invalid-")), path.name
    # Listed files exist.
    for name in re.findall(r"`examples/([^`]+)`", readme):
        assert (folder / "examples" / name).is_file(), f"{language}: README lists missing {name}"


@pytest.mark.parametrize("language", ["smithy", "cue", "linkml", "typespec", "kcl", "schematron", "frictionless"])
def test_schema_languages_have_valid_and_invalid_examples(language):
    names = [p.name for p in (LANG / language / "examples").iterdir()]
    assert any(n.startswith("valid-") for n in names)
    assert any(n.startswith("invalid-") for n in names)


def test_example_scores_agree_with_c3l():
    for language in ["cue", "linkml", "typespec", "kcl"]:
        for path in (LANG / language / "examples").glob("*.json"):
            score = json.loads(path.read_text(encoding="utf-8")).get("score")
            if path.name.startswith("valid-"):
                assert c3l.is_valid(score), path
            if path.name.startswith("invalid-score-"):
                assert not c3l.is_valid(score), path

def test_workflow_uses_only_the_locked_actions():
    text = (ROOT / ".github" / "workflows" / "config-languages.yml").read_text(encoding="utf-8")
    assert set(re.findall(r"uses: (\S+)", text)) <= {"actions/checkout@v7.0.1", "actions/setup-python@v7.1.0"}
    assert "permissions:\n  contents: read" in text
    for language in LANGUAGES:
        assert f"check_config_languages.sh {language}" in text, language


def test_typespec_build_outputs_are_ignored():
    ignored = (LANG / "typespec" / ".gitignore").read_text(encoding="utf-8").split()
    assert {"node_modules/", "tsp-output/"} <= set(ignored)
