"""Tests for scripts/validate_ratings.py."""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "validate_ratings.py"
FIXTURE = ROOT / "tests" / "fixtures" / "ratings-sample.csv"

_spec = importlib.util.spec_from_file_location("validate_ratings", SCRIPT)
vr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vr)

HEADER = ",".join(vr.COLUMNS)


def write_csv(tmp_path, body, header=HEADER, encoding="utf-8"):
    path = tmp_path / "ratings.csv"
    path.write_bytes((header + "\n" + body).encode(encoding))
    return str(path)


def codes(result):
    return [(p["row"], p["code"]) for p in result["problems"]]


# --- the synthetic fixture, one expected problem per row ---------------------


def test_fixture_problems():
    result = vr.validate(str(FIXTURE))
    assert codes(result) == [
        (5, "invalid_score"),
        (6, "invalid_score"),
        (7, "decimal"),
        (8, "non_numeric"),
        (9, "leading_zeros"),
        (10, "whitespace"),
        (11, "wrong_denominator"),
        (12, "column_count"),
        (13, "column_count"),
        (14, "star_mismatch"),
        (15, "bad_star_rating"),
    ]
    assert result["rows"] == 15
    assert result["skipped"] == 1
    assert result["checked"] == 12  # 15 rows, minus 1 skipped, minus 2 with the wrong column count
    assert not result["ok"]


def test_fixture_messages_carry_row_title_and_expected_value():
    result = vr.validate(str(FIXTURE))
    by_row = {p["row"]: p for p in result["problems"]}
    assert by_row[14]["title"] == "Example Star Mismatch"
    assert "expected 3.75" in by_row[14]["message"]
    assert "267" in by_row[14]["message"]
    assert "351" in by_row[6]["message"]
    assert "missing" in by_row[12]["message"]
    assert "extra" in by_row[13]["message"]


def test_multiline_review_and_serialized_form_pass():
    result = vr.validate(str(FIXTURE))
    rows_with_problems = {p["row"] for p in result["problems"]}
    assert 4 not in rows_with_problems  # quoted multi-line review, "267/350"
    assert 16 not in rows_with_problems  # score 9 -> 0.25 stars (clamped, half up)
    assert 2 not in rows_with_problems


# --- single-case checks ------------------------------------------------------


@pytest.mark.parametrize("cell", ["267", "267/350", "1", "350/350", "1/350"])
def test_accepted_forms(tmp_path, cell):
    path = write_csv(tmp_path, f"T,A,read,,,,{cell}\n")
    assert vr.validate(path)["ok"]


@pytest.mark.parametrize(
    "cell,code",
    [
        ("0", "invalid_score"),
        ("351", "invalid_score"),
        ("-5", "invalid_score"),
        ("267.5", "decimal"),
        ("267.0", "decimal"),
        ("abc", "non_numeric"),
        ("1e2", "non_numeric"),
        ("007", "leading_zeros"),
        ("0267/350", "leading_zeros"),
        (" 267", "whitespace"),
        ("267 ", "whitespace"),
        ("267 /350", "whitespace"),
        ("267/351", "wrong_denominator"),
        ("267/35", "wrong_denominator"),
        ("267/", "wrong_denominator"),
        ("2/6/350", "non_numeric"),
        ("   ", "whitespace"),
    ],
)
def test_bad_ratings(tmp_path, cell, code):
    path = write_csv(tmp_path, f'T,A,read,,,,"{cell}"\n')
    result = vr.validate(path)
    assert code in [p["code"] for p in result["problems"]]
    assert not result["ok"]


def test_empty_rating_is_skipped_not_flagged(tmp_path):
    path = write_csv(tmp_path, "T,A,to-read,,,,\nU,A,to-read,,3,,\n")
    result = vr.validate(path)
    assert result["ok"]
    assert (result["checked"], result["skipped"]) == (0, 2)


def test_star_rating_uses_quarter_stars(tmp_path):
    # 175/350 = 2.5 stars exactly; 176 -> 1.257.. -> 2.50 ; 267 -> 3.75
    path = write_csv(tmp_path, "A,x,read,,2.5,,175\nB,x,read,,2.50,,176\nC,x,read,,2.75,,176\n")
    result = vr.validate(path)
    assert codes(result) == [(4, "star_mismatch")]
    assert "expected 2.50" in result["problems"][0]["message"]


def test_empty_star_rating_is_not_compared(tmp_path):
    assert vr.validate(write_csv(tmp_path, "A,x,read,,,,175\n"))["ok"]


def test_utf8_bom_is_accepted(tmp_path):
    path = write_csv(tmp_path, "Café,x,read,,,,175\n", header="﻿" + HEADER)
    assert vr.validate(path)["ok"]


def test_crlf_line_endings(tmp_path):
    path = tmp_path / "ratings.csv"
    path.write_bytes((HEADER + "\r\nA,x,read,,,,175\r\nB,x,read,,,,0\r\n").encode())
    assert codes(vr.validate(str(path))) == [(3, "invalid_score")]


def test_row_numbers_count_records_not_lines(tmp_path):
    path = write_csv(tmp_path, 'A,x,read,,,"one\ntwo\nthree",175\nB,x,read,,,,0\n')
    assert codes(vr.validate(path)) == [(3, "invalid_score")]


# --- unreadable input --------------------------------------------------------


def test_missing_file(tmp_path):
    with pytest.raises(vr.InputError):
        vr.validate(str(tmp_path / "nope.csv"))


def test_not_utf8(tmp_path):
    path = tmp_path / "ratings.csv"
    path.write_bytes(b"Title\n\xff\xfe\x00bad\n")
    with pytest.raises(vr.InputError):
        vr.validate(str(path))


def test_empty_file(tmp_path):
    path = tmp_path / "ratings.csv"
    path.write_bytes(b"")
    with pytest.raises(vr.InputError):
        vr.validate(str(path))


def test_wrong_header(tmp_path):
    path = write_csv(tmp_path, "A,x,read,,,,175\n", header="Title,Authors,Rating")
    with pytest.raises(vr.InputError):
        vr.validate(path)


# --- command line and exit codes --------------------------------------------


def run(*args):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=env
    )


def test_exit_0_when_clean(tmp_path):
    proc = run(write_csv(tmp_path, "A,x,read,,3.75,,267\nB,x,to-read,,,,\n"))
    assert proc.returncode == 0
    assert "0 problem(s)" in proc.stdout


def test_exit_1_with_problems_and_text_output():
    proc = run(str(FIXTURE))
    assert proc.returncode == 1
    assert "row 14, 'Example Star Mismatch'" in proc.stdout
    assert "expected 3.75" in proc.stdout


def test_exit_2_on_missing_file(tmp_path):
    proc = run(str(tmp_path / "nope.csv"))
    assert proc.returncode == 2
    assert "error:" in proc.stderr


def test_exit_2_on_wrong_header(tmp_path):
    proc = run(write_csv(tmp_path, "", header="a,b"))
    assert proc.returncode == 2


def test_json_output():
    proc = run(str(FIXTURE), "--json")
    assert proc.returncode == 1
    data = json.loads(proc.stdout)
    assert data["ok"] is False
    assert data["skipped"] == 1
    assert {"row", "title", "code", "message"} <= set(data["problems"][0])


def test_json_output_clean_and_error(tmp_path):
    clean = run(write_csv(tmp_path, "A,x,read,,,,267\n"), "--json")
    assert clean.returncode == 0 and json.loads(clean.stdout)["ok"] is True
    bad = run(str(tmp_path / "nope.csv"), "--json")
    assert bad.returncode == 2 and "error" in json.loads(bad.stdout)


def test_extra_columns_and_any_order_are_accepted(tmp_path):
    """A real export carries more columns than the seven the validator reads."""
    path = tmp_path / "ratings.csv"
    path.write_text(
        '"Title","Authors","Contributors","ISBN/UID","Read Status","Date Added",'
        '"Last Date Read","Dates Read","Star Rating","Review","Key","C3L Rating"\n'
        '"Example A","Sample Author 1","","","read","","","","3.75","","k1","267"\n'
        '"Example B","Sample Author 2","","","read","","","","4.0","","k2","267/350"\n'
        '"Example C","Sample Author 3","","","read","","","","5.0","","k3","351"\n',
        encoding="utf-8",
    )
    result = vr.validate(str(path))
    assert result["rows"] == 3 and result["checked"] == 3
    assert [p["row"] for p in result["problems"]] == [3, 4]
    assert "expected 3.75" in result["problems"][0]["message"]


def test_a_missing_required_column_is_an_input_error(tmp_path):
    path = tmp_path / "ratings.csv"
    path.write_text('"Title","Authors","Star Rating"\n"Example A","Sample Author 1","4"\n', encoding="utf-8")
    with pytest.raises(vr.InputError, match="missing: Read Status"):
        vr.validate(str(path))
