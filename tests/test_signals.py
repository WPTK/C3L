"""Tests for the signalling-system encodings in signals/.

Pure-Python items are round-tripped in process over all 350 scores, the
committed text artifacts for 267 are compared byte for byte with what the
encoders produce, and every decoder must reject a corrupted artifact (one hole,
dot, tone, segment, click or byte changed) instead of returning a wrong score.
The barcode item needs zint and external decoders and is run by
scripts/build_signals.sh and the signals workflow, not here.
"""

import importlib
import math
import re
import sys
from array import array
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from signals.common import SCORES, DecodeError  # noqa: E402

PURE = ["roman", "numerals", "braille", "morse", "dtmf", "punchcard", "papertape",
        "semaphore", "sevensegment", "midi", "tapcode"]


def mod(name):
    return importlib.import_module(f"signals.{name}")


def rejects(decoder, artifact):
    with pytest.raises(DecodeError):
        decoder(artifact)


def flip_char(text, index, chars):
    return text[:index] + (chars[1] if text[index] == chars[0] else chars[0]) + text[index + 1 :]


@pytest.mark.parametrize("name", PURE)
def test_round_trip_all_350(name):
    assert mod(name).verify() == len(SCORES) == 350


@pytest.mark.parametrize("name", PURE)
def test_committed_text_artifacts_for_267(name):
    expected = mod(name).text_artifacts(267)
    folder = ROOT / "signals" / name / "example"
    assert sorted(p.name for p in folder.iterdir()) == sorted(expected)
    for filename, content in expected.items():
        committed = (folder / filename).read_bytes()
        assert committed == content.encode("utf-8"), filename
        assert b"\r" not in committed


# ---- roman -----------------------------------------------------------------
@pytest.mark.parametrize("bad", [
    "IIII/CCCL", "IC/CCCL", "VX/CCCL", "iv/CCCL", "/CCCL", "CCCLI/CCCL", "IV/CCCL ", "IV/350",
    "IV/CCCXLIX", "XXXX/CCCL", "VV/CCCL", "IV", "IV/CCCL/IV", "MCMXCIV/CCCL", "CCCLX/CCCL",
])
def test_roman_rejects_non_canonical(bad):
    rejects(mod("roman").decode, bad)


def test_roman_examples():
    r = mod("roman")
    assert r.encode(267) == "CCLXVII/CCCL"
    assert r.encode(350) == "CCCL/CCCL"
    assert r.encode(1) == "I/CCCL"
    assert r.decode("CCCXLIX/CCCL") == 349
    assert r.decode("CCCXLVIII/CCCL") == 348


# ---- numerals --------------------------------------------------------------
def test_numeral_examples():
    n = mod("numerals")
    assert n.encode("greek", 267) == "σξζʹ/τνʹ"
    assert n.encode("mayan", 267) == "\U0001d2ed\U0001d2e7/\U0001d2f1\U0001d2ea"
    assert n.encode("suzhou", 123).startswith("〡二")  # a horizontal 2 after a vertical 1


def test_numeral_systems_are_strict():
    n = mod("numerals")
    for system in n.SYSTEMS:
        good = n.encode(system, 267)
        numerator = good.split("/")[0]
        for bad in ("", good + "/" + good, numerator, numerator + "/" + n.encode(system, 349),
                    n.encode(system, 351) + "/" + n.encode(system, 350)):
            rejects(lambda x: n.decode(system, x), bad)
    den = n.encode("mayan", 350)
    rejects(lambda x: n.decode("mayan", x), "\U0001d2e0\U0001d2e7/" + den)  # leading zero place
    rejects(lambda x: n.decode("greek", x), "σξζ/τνʹ")  # no numeral sign
    rejects(lambda x: n.decode("greek", x), "ζξσʹ/τνʹ")  # letters out of order
    rejects(lambda x: n.decode("egyptian", x), "\U000133e4\U00013386\U00013362/" + n.encode("egyptian", 350))
    rejects(lambda x: n.decode("suzhou", x), "〢二/" + n.encode("suzhou", 350))  # horizontal 2 after a vertical 2
    rejects(lambda x: n.decode("rods", x), "\U0001d369\U0001d36a/" + n.encode("rods", 350))  # both tens-form signs


# ---- braille ---------------------------------------------------------------
def test_braille_every_flipped_dot_is_rejected():
    b = mod("braille")
    for score in (1, 70, 267, 350):
        cells = b.encode(score)
        for i, ch in enumerate(cells):
            for bit in range(6):
                bad = cells[:i] + chr(ord(ch) ^ (1 << bit)) + cells[i + 1 :]
                rejects(b.decode, bad)


def test_braille_every_flipped_svg_dot_is_rejected():
    b = mod("braille")
    markup = b.svg(267)
    spans = [m.span() for m in re.finditer(r"<circle [^>]*/>", markup)]
    assert len(spans) == 6 * len(b.cells("267/3503")) == 6 * 11
    for start, end in spans:
        circle = markup[start:end]
        if 'fill="#000"' in circle:
            flipped = circle.replace('fill="#000"', 'fill="#fff"')
        else:
            flipped = circle.replace('fill="#fff" stroke="#999" stroke-width="1"', 'fill="#000"')
        assert flipped != circle
        rejects(b.decode_svg, markup[:start] + flipped + markup[end:])


# ---- punched card ----------------------------------------------------------
def test_punchcard_every_flipped_hole_is_rejected():
    p = mod("punchcard")
    for score in (1, 267, 350):
        text = p.hole_map(score)
        for i, ch in enumerate(text):
            if ch in "O.":
                rejects(p.decode_hole_map, flip_char(text, i, "O."))


def test_punchcard_svg_holes():
    p = mod("punchcard")
    markup = p.svg(267)
    holes = [m.span() for m in re.finditer(r'<rect x="\d+" y="\d+" width="6" height="9" fill="#000"/>', markup)]
    assert len(holes) == 9  # eight characters, the slash has two holes
    for start, end in holes:
        rejects(p.decode_svg, markup[:start] + markup[end:])  # a hole filled in
    extra = '<rect x="{}" y="{}" width="6" height="9" fill="#000"/>\n'.format(p.X0 + p.DX * 20, p.Y0)
    rejects(p.decode_svg, markup.replace("<text", extra + "<text", 1))  # a hole added in a blank column


# ---- paper tape ------------------------------------------------------------
def test_papertape_every_flipped_hole_is_rejected():
    t = mod("papertape")
    for score in (1, 267, 350):
        text = t.hole_map(score)
        for i, ch in enumerate(text):
            if ch == "\n":
                continue
            bad = text[:i] + ("." if ch in "O*" else ("*" if i % 7 == 2 else "O")) + text[i + 1 :]
            rejects(t.decode_hole_map, bad)


def test_papertape_svg_holes():
    t = mod("papertape")
    markup = t.svg(267)
    for m in re.finditer(r"<circle [^>]*/>", markup):
        rejects(t.decode_svg, markup[: m.start()] + markup[m.end() :])


def test_papertape_codes():
    t = mod("papertape")
    assert t.FIGURES["1"] == 0b10111 and t.FIGURES["/"] == 0b11101 and t.FIGS == 0b11011
    assert t.hole_map(267).splitlines()[2] == "OO*.OO"  # the figure shift, 11011


# ---- seven segment and dot matrix ------------------------------------------
def test_sevensegment_every_flipped_segment_is_rejected():
    s = mod("sevensegment")
    for score in (1, 267, 350):
        bits = s.bit_table(score)
        for i, ch in enumerate(bits):
            if ch in "01":
                rejects(s.decode_bit_table, flip_char(bits, i, "01"))
        dots = s.dot_matrix(score)
        for i, ch in enumerate(dots):
            if ch in "#.":
                rejects(s.decode_dot_matrix, flip_char(dots, i, "#."))


def test_sevensegment_svg_flips():
    s = mod("sevensegment")
    for maker, decoder, pattern in (
        (s.svg, s.decode_svg, r"<polygon [^>]*/>"),
        (s.matrix_svg, s.decode_matrix_svg, r"<circle [^>]*/>"),
    ):
        markup = maker(267)
        for m in re.finditer(pattern, markup):
            element = m.group(0)
            flipped = element.replace(s.LIT, "@@").replace(s.OFF, s.LIT).replace("@@", s.OFF)
            assert flipped != element
            rejects(decoder, markup[: m.start()] + flipped + markup[m.end() :])


def test_sevensegment_patterns_are_distinct():
    s = mod("sevensegment")
    assert len(set(s._BITS.values())) == 11 and len(set(s.GLYPHS.values())) == 11


# ---- semaphore and pennants ------------------------------------------------
def test_semaphore_every_changed_position_is_rejected():
    m = mod("semaphore")
    lines = m.position_list(267).split("\n")[:-1]
    for i, line in enumerate(lines):
        parts0 = line.split(" ")
        for field in (1, 2):
            for value in "01234567":
                if parts0[field] == value:
                    continue
                parts = list(parts0)
                parts[field] = value
                bad = lines[:i] + [" ".join(parts)] + lines[i + 1 :]
                rejects(m.decode_position_list, "\n".join(bad) + "\n")


def test_pennants_every_changed_pennant_is_rejected():
    m = mod("semaphore")
    items = m.pennant_list(267).split("\n")[:-1]
    for i, item in enumerate(items):
        for other in list(m.PENNANT_NAMES) + [m.CODE]:
            if other != item:
                rejects(m.decode_pennant_list, "\n".join(items[:i] + [other] + items[i + 1 :]) + "\n")


# ---- tap code --------------------------------------------------------------
def test_tapcode_text_every_changed_group_is_rejected():
    t = mod("tapcode")
    assert t.POSITION["A"] == (1, 1) and t.POSITION["Z"] == (5, 5) and t.POSITION["0"] == (6, 1)
    lines = t.tap_text(267).splitlines()
    assert lines[0] == "...... ..."  # 2 is row 6, column 3
    for i in range(len(lines)):
        for group in (0, 1):
            for delta in (-1, 1):
                parts = lines[i].split(" ")
                n = len(parts[group]) + delta
                if n < 1:
                    continue
                parts[group] = "." * n
                bad = "\n".join(lines[:i] + [" ".join(parts)] + lines[i + 1 :]) + "\n"
                rejects(t.decode_text, bad)


def click_spans(t, score):
    """Sample ranges of every click, from the timing rules."""
    spans, pos = [], round(t.PAD * t.RATE)
    positions = t.taps(score)
    for k, (r, c) in enumerate(positions):
        for group, count in enumerate((r, c)):
            for n in range(count):
                spans.append((pos, pos + t.CLICK_SAMPLES))
                if n < count - 1:
                    gap = t.GAP_TAP
                elif group == 0:
                    gap = t.GAP_GROUP
                else:
                    gap = t.GAP_CHAR if k < len(positions) - 1 else t.PAD
                pos += round(gap * t.RATE)
    return spans


def test_tapcode_every_missing_or_added_click_is_rejected():
    t = mod("tapcode")
    base = t.samples(267)
    spans = click_spans(t, 267)
    assert len(spans) == sum(r + c for r, c in t.taps(267))
    for s, e in spans:
        a = array("h", base)
        a[s:e] = array("h", [0] * (e - s))
        rejects(t.decode_samples, a)
    a = array("h", base)  # an extra click inside the first group's gap
    s0, e0 = spans[0]
    a[e0 + 2000 : e0 + 2000 + t.CLICK_SAMPLES] = a[s0:e0]
    rejects(t.decode_samples, a)


def test_tapcode_wav_rejects_garbage():
    t = mod("tapcode")
    rejects(t.decode_wav, b"RIFF")
    rejects(t.decode_wav, t.wav(267)[:44])


# ---- morse -----------------------------------------------------------------
def test_morse_table():
    m = mod("morse")
    assert m.CODE["0"] == "-----" and m.CODE["1"] == ".----" and m.CODE["/"] == "-..-."
    assert m.morse_text(267) == "..--- -.... --... -..-. ...-- ..... ----- ...--"


def test_morse_text_flips_and_unit_flips():
    m = mod("morse")
    for score in (1, 267, 350):
        text = m.morse_text(score)
        for i, ch in enumerate(text):
            if ch in ".-":
                rejects(m.decode_text, flip_char(text, i, ".-"))
        units = m.units(score)
        for i in range(len(units)):
            # Timing is read with tolerance: a dash cut to two units is still a dash.
            # A flipped unit may therefore still decode, but never to a wrong score.
            try:
                assert m.decode_units(flip_char(units, i, "10")) == score
            except DecodeError:
                pass


def element_spans(m, score):
    spans, pos = [], m.PAD_UNITS * m.UNIT_SAMPLES
    for tone, length in m._runs_of(m.units(score)):
        if tone:
            spans.append((pos, pos + length * m.UNIT_SAMPLES))
        pos += length * m.UNIT_SAMPLES
    return spans


def test_morse_wav_every_silenced_element_is_rejected():
    m = mod("morse")
    base = m.samples(267)
    spans = element_spans(m, 267)
    assert len(spans) == sum(len(m.CODE[c]) for c in "267/3503")
    for s, e in spans:
        a = array("h", base)
        a[s:e] = array("h", [0] * (e - s))
        rejects(m.decode_samples, a)
    # a dot added in the gap after the first character's last element
    dot = array("h", base[spans[0][0] : spans[0][0] + m.UNIT_SAMPLES])
    gap_start = spans[4][1] + m.UNIT_SAMPLES
    a = array("h", base)
    a[gap_start : gap_start + m.UNIT_SAMPLES] = dot
    rejects(m.decode_samples, a)


def test_morse_wav_format():
    m = mod("morse")
    data = m.wav(267)
    assert data[:4] == b"RIFF" and data[8:12] == b"WAVE"
    assert int.from_bytes(data[22:24], "little") == 1  # mono
    assert int.from_bytes(data[24:28], "little") == 8000
    rejects(m.decode_wav, data[:30])


# ---- DTMF ------------------------------------------------------------------
def test_dtmf_keys_and_frequencies():
    d = mod("dtmf")
    assert d.keys(267) == "267*3503"
    assert d.KEY_FREQS["1"] == (697, 1209) and d.KEY_FREQS["*"] == (941, 1209) and d.KEY_FREQS["0"] == (941, 1336)


def test_dtmf_every_damaged_tone_is_rejected():
    d = mod("dtmf")
    base = d.samples(267)
    tone_n, gap_n, pad_n = round(d.TONE_S * d.RATE), round(d.GAP_S * d.RATE), round(d.PAD_S * d.RATE)
    for k, key in enumerate(d.keys(267)):
        start = pad_n + k * (tone_n + gap_n)
        f_row, f_col = d.KEY_FREQS[key]
        for kept in (f_row, f_col):  # one of the two tones dropped
            a = array("h", base)
            for n in range(tone_n):
                a[start + n] = round(32767 * 0.8 * math.sin(2 * math.pi * kept * n / d.RATE))
            rejects(d.decode_samples, a)
        a = array("h", base)  # the whole tone silenced
        a[start : start + tone_n] = array("h", [0] * tone_n)
        rejects(d.decode_samples, a)
        for col in d.COLS:  # another key's column tone in place of this one's
            if col != f_col:
                a = array("h", base)
                for n in range(tone_n):
                    t = n / d.RATE
                    a[start + n] = round(32767 * 0.4 * (math.sin(2 * math.pi * f_row * t) + math.sin(2 * math.pi * col * t)))
                rejects(d.decode_samples, a)


# ---- MIDI ------------------------------------------------------------------
def test_midi_notes():
    m = mod("midi")
    assert m.pitches(267) == [62, 66, 67, 70, 63, 65, 60, 75, 63]  # 2 6 7 / 3 5 0, Good, check 3
    assert m.pitches(1)[-2] == 72 and m.pitches(350)[-2] == 76
    data = m.midi_file(267)
    assert data[:4] == b"MThd" and data[14:18] == b"MTrk"


def test_midi_every_changed_byte_is_rejected():
    m = mod("midi")
    for score in (1, 267, 350):
        data = m.midi_file(score)
        for i in range(len(data)):
            for mask in (0x01, 0x80):
                bad = bytearray(data)
                bad[i] ^= mask
                rejects(m.decode, bytes(bad))
        rejects(m.decode, data + b"\x00")
        rejects(m.decode, data[:-1])


# ---- the build script ------------------------------------------------------
def test_build_script_has_a_function_per_item():
    text = (ROOT / "scripts" / "build_signals.sh").read_text(encoding="utf-8")
    assert "\r" not in text
    for name in PURE + ["barcode"]:
        assert re.search(rf"^item_{name}\(\) \{{", text, re.M), name
