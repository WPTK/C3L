"""Tap code, the 5x5 Polybius square knock code, extended to digits and the slash.

Letters keep the usual square (K is sent as C):

    1: A B C D E     2: F G H I J     3: L M N O P     4: Q R S T U     5: V W X Y Z

The extension adds rows below the square, using columns 1 to 5 as before:

    6: 0 1 2 3 4     7: 5 6 7 8 9     8: /

A character is the taps of its row, a pause, then the taps of its column. The
text is the serialization and its check digit, so "2" is six taps then three
taps. In the text form each character is one line, row taps then a space then
column taps, a tap being a dot. In the audio each tap is a 4 ms click of a
1500 Hz sine under a raised-cosine window, 8000 Hz, mono, 16-bit. The silence
after a click is 100 ms between taps of one group, 400 ms between the row group
and the column group, and 1000 ms between characters, with 500 ms before and
after.
"""

from __future__ import annotations

import io
import math
import sys
import wave
from array import array

from signals.common import SCORES, DecodeError, frame, unframe

SQUARE = ("ABCDE", "FGHIJ", "LMNOP", "QRSTU", "VWXYZ", "01234", "56789", "/")
POSITION = {ch: (r + 1, c + 1) for r, row in enumerate(SQUARE) for c, ch in enumerate(row)}
_BY_POSITION = {v: k for k, v in POSITION.items()}

RATE = 8000
CLICK_SAMPLES = 32
FREQUENCY = 1500
AMPLITUDE = 0.8
GAP_TAP, GAP_GROUP, GAP_CHAR, PAD = 0.100, 0.400, 1.000, 0.500
BLOCK = 16


def taps(score: int) -> list[tuple[int, int]]:
    return [POSITION[c] for c in frame(score)]


def tap_text(score: int) -> str:
    return "".join("." * r + " " + "." * c + "\n" for r, c in taps(score))


def _from_positions(positions: list[tuple[int, int]]) -> int:
    chars = ""
    for pos in positions:
        if pos not in _BY_POSITION:
            raise DecodeError(f"no character at row {pos[0]}, column {pos[1]}")
        chars += _BY_POSITION[pos]
    return unframe(chars)


def decode_text(text: str) -> int:
    lines = text.split("\n")
    if lines[-1] != "":
        raise DecodeError("tap text must end with a newline")
    positions = []
    for line in lines[:-1]:
        parts = line.split(" ")
        if len(parts) != 2 or any(set(p) - {"."} or not p for p in parts):
            raise DecodeError(f"bad tap line: {line!r}")
        positions.append((len(parts[0]), len(parts[1])))
    return _from_positions(positions)


def _click() -> array:
    return array(
        "h",
        [
            round(32767 * AMPLITUDE * (0.5 - 0.5 * math.cos(2 * math.pi * (i + 0.5) / CLICK_SAMPLES))
                  * math.sin(2 * math.pi * FREQUENCY * i / RATE))
            for i in range(CLICK_SAMPLES)
        ],
    )


_SILENCE: dict[int, array] = {}


def _silence(n: int) -> array:
    if n not in _SILENCE:
        _SILENCE[n] = array("h", [0]) * n
    return _SILENCE[n]


def samples(score: int) -> array:
    click = _click()
    out = array("h", _silence(round(PAD * RATE)))
    positions = taps(score)
    for k, (r, c) in enumerate(positions):
        for group, count in enumerate((r, c)):
            for t in range(count):
                out.extend(click)
                last = t == count - 1
                if not last:
                    gap = GAP_TAP
                elif group == 0:
                    gap = GAP_GROUP
                else:
                    gap = GAP_CHAR if k < len(positions) - 1 else PAD
                out.extend(_silence(round(gap * RATE) - CLICK_SAMPLES))
    return out


def wav(score: int) -> bytes:
    a = samples(score)
    if sys.byteorder == "big":
        a.byteswap()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(a.tobytes())
    return buf.getvalue()


def decode_wav(data: bytes) -> int:
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            if (w.getnchannels(), w.getsampwidth(), w.getframerate()) != (1, 2, RATE):
                raise DecodeError("expected mono, 16-bit, 8000 Hz")
            raw = w.readframes(w.getnframes())
    except (wave.Error, EOFError) as exc:
        raise DecodeError(f"not a WAV file: {exc}") from None
    a = array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()
    return decode_samples(a)


def decode_samples(a) -> int:
    env = [sum(map(abs, a[i : i + BLOCK])) for i in range(0, len(a) - BLOCK + 1, BLOCK)]
    if not env or max(env) == 0:
        raise DecodeError("silence")
    threshold = max(env) / 4
    onsets = []  # block index where each click starts
    prev = False
    for i, e in enumerate(env):
        now = e >= threshold
        if now and not prev:
            onsets.append(i)
        prev = now
    if not onsets:
        raise DecodeError("no clicks")
    block_s = BLOCK / RATE
    groups: list[int] = [1]
    boundaries: list[str] = []  # "group" or "char" after each group
    for a_, b_ in zip(onsets, onsets[1:]):
        gap = (b_ - a_) * block_s
        if gap < 0.25:
            groups[-1] += 1
        elif gap < 0.70:
            boundaries.append("group")
            groups.append(1)
        elif gap < 1.70:
            boundaries.append("char")
            groups.append(1)
        else:
            raise DecodeError("gap longer than a character gap")
    if len(groups) % 2:
        raise DecodeError("odd number of groups")
    expected = ["group", "char"] * (len(groups) // 2)
    if boundaries != expected[:-1]:
        raise DecodeError("groups are not paired into characters")
    return _from_positions(list(zip(groups[0::2], groups[1::2])))


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.txt": tap_text(score)}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {f"{score}.wav": wav(score)}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_text(tap_text(s)) == s
        assert decode_wav(wav(s)) == s
        n += 1
    return n
