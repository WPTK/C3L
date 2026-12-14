"""A Standard MIDI File that spells the serialization as notes.

One pitch per character: the digits 0 to 9 are MIDI notes 60 to 69 (C4 up to
A4), the slash is note 70 (B-flat 4). After the characters of "N/350" comes one
note for the band: Poor 72, Fair 73, Average 74, Good 75, Excellent 76. The
last note is the check digit, as the pitch of its digit. The file is format 0,
480 ticks per quarter note, 120 beats per minute, one channel, every note an
eighth note (240 ticks) of velocity 80 starting right after the one before.
"""

from __future__ import annotations

import c3l
from signals.common import SCORES, DecodeError, check_digit, text, unframe

DIGIT_BASE = 60
SLASH_NOTE = 70
BAND_BASE = 72
TICKS = 480
NOTE_TICKS = 240
VELOCITY = 80


def pitches(score: int) -> list[int]:
    s = text(score)
    notes = [SLASH_NOTE if c == "/" else DIGIT_BASE + int(c) for c in s]
    notes.append(BAND_BASE + c3l.BANDS.index(c3l.band(score)))
    notes.append(DIGIT_BASE + int(check_digit(s)))
    return notes


def midi_file(score: int) -> bytes:
    track = bytearray(b"\x00\xff\x51\x03\x07\xa1\x20")  # tempo: 500000 us per quarter
    for p in pitches(score):
        track += bytes([0x00, 0x90, p, VELOCITY, 0x81, 0x70, 0x80, p, 0x40])  # 240 = 0x81 0x70
    track += b"\x00\xff\x2f\x00"
    header = b"MThd" + (6).to_bytes(4, "big") + (0).to_bytes(2, "big") + (1).to_bytes(2, "big") + TICKS.to_bytes(2, "big")
    return header + b"MTrk" + len(track).to_bytes(4, "big") + bytes(track)


def decode(data: bytes) -> int:
    if data[:4] != b"MThd" or data[14:18] != b"MTrk" or len(data) < 22:
        raise DecodeError("not a format 0 MIDI file of this encoding")
    if int.from_bytes(data[18:22], "big") != len(data) - 22:
        raise DecodeError("track length does not match")
    body = data[22:]
    prefix = b"\x00\xff\x51\x03\x07\xa1\x20"
    if not body.startswith(prefix) or not body.endswith(b"\x00\xff\x2f\x00"):
        raise DecodeError("tempo or end of track missing")
    events = body[len(prefix) : -4]
    if len(events) % 9:
        raise DecodeError("notes are not nine bytes each")
    notes = []
    for i in range(0, len(events), 9):
        ev = events[i : i + 9]
        if ev[0] != 0 or ev[1] != 0x90 or ev[8:9] != b"\x40" or ev[6] != 0x80 or ev[7] != ev[2]:
            raise DecodeError("a note is not a note-on followed by its note-off")
        notes.append(ev[2])
    if len(notes) < 5:
        raise DecodeError("too few notes")
    chars = ""
    for p in notes[:-2]:
        if p == SLASH_NOTE:
            chars += "/"
        elif DIGIT_BASE <= p <= DIGIT_BASE + 9:
            chars += str(p - DIGIT_BASE)
        else:
            raise DecodeError(f"note {p} is not a digit or the slash")
    band_note, check_note = notes[-2], notes[-1]
    if not DIGIT_BASE <= check_note <= DIGIT_BASE + 9:
        raise DecodeError("last note is not a digit")
    score = unframe(chars + str(check_note - DIGIT_BASE))
    if band_note != BAND_BASE + c3l.BANDS.index(c3l.band(score)):
        raise DecodeError("band note does not match the score")
    if midi_file(score) != data:
        raise DecodeError("file is not the canonical encoding")
    return score


def text_artifacts(score: int) -> dict[str, str]:
    names = " ".join(str(p) for p in pitches(score))
    return {f"{score}.notes.txt": names + "\n"}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {f"{score}.mid": midi_file(score)}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode(midi_file(s)) == s
        n += 1
    return n
