"""International Morse code (ITU-R M.1677-1): text, timing units and audio.

The characters are the serialization and its check digit. Timing is the
standard 1:3:7: a dot is one unit on, a dash three, one unit off between the
elements of a character, three between characters. The audio is a 600 Hz sine
tone, 8000 Hz sampling, mono, 16-bit, one unit = 15 ms, with 2 ms raised-cosine
edges on every element and seven units of silence before and after.
"""

from __future__ import annotations

import io
import math
import wave
from array import array

from signals.common import SCORES, DecodeError, frame, unframe

CODE = {
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    "/": "-..-.",
}
_BY_CODE = {v: k for k, v in CODE.items()}

RATE = 8000
FREQUENCY = 600
UNIT_SAMPLES = 120  # 15 ms
EDGE_SAMPLES = 16  # 2 ms
AMPLITUDE = 0.8
PAD_UNITS = 7
BLOCK = 16  # envelope block, 2 ms


def morse_text(score: int) -> str:
    return " ".join(CODE[c] for c in frame(score))


def decode_text(s: str) -> int:
    chars = ""
    for word in s.split(" "):
        if word not in _BY_CODE:
            raise DecodeError(f"not a Morse character: {word!r}")
        chars += _BY_CODE[word]
    return unframe(chars)


def units(score: int) -> str:
    """One character per time unit: 1 is tone, 0 is silence. No padding."""
    return "000".join("0".join("1" if e == "." else "111" for e in CODE[c]) for c in frame(score))


def decode_units(u: str) -> int:
    if not u or set(u) - {"0", "1"} or u[0] != "1" or u[-1] != "1":
        raise DecodeError("units must be 0 and 1, starting and ending with tone")
    runs = []
    i = 0
    while i < len(u):
        j = i
        while j < len(u) and u[j] == u[i]:
            j += 1
        runs.append((u[i], j - i))
        i = j
    return _decode_runs([(c == "1", n) for c, n in runs], unit=1.0)


def _decode_runs(runs: list[tuple[bool, float]], unit: float) -> int:
    """Runs of (tone?, length). Boundaries sit at two units."""
    chars, current = [], ""
    for tone, length in runs:
        if tone:
            current += "." if length < 2 * unit else "-"
        elif length < 2 * unit:
            pass  # gap inside a character
        elif length < 5 * unit:
            chars.append(current)
            current = ""
        else:
            raise DecodeError("gap longer than a character gap")
    chars.append(current)
    text = ""
    for code in chars:
        if code not in _BY_CODE:
            raise DecodeError(f"not a Morse character: {code!r}")
        text += _BY_CODE[code]
    return unframe(text)


def _element(units_on: int) -> array:
    n = units_on * UNIT_SAMPLES
    out = array("h")
    for i in range(n):
        env = 1.0
        if i < EDGE_SAMPLES:
            env = 0.5 - 0.5 * math.cos(math.pi * i / EDGE_SAMPLES)
        elif i >= n - EDGE_SAMPLES:
            env = 0.5 - 0.5 * math.cos(math.pi * (n - 1 - i) / EDGE_SAMPLES)
        out.append(round(32767 * AMPLITUDE * env * math.sin(2 * math.pi * FREQUENCY * i / RATE)))
    return out


def samples(score: int) -> array:
    dot, dash = _element(1), _element(3)
    out = array("h", [0] * (PAD_UNITS * UNIT_SAMPLES))
    for tone, length in _runs_of(units(score)):
        if tone:
            out.extend(dot if length == 1 else dash)
        else:
            out.extend([0] * (length * UNIT_SAMPLES))
    out.extend([0] * (PAD_UNITS * UNIT_SAMPLES))
    return out


def _runs_of(u: str):
    i = 0
    while i < len(u):
        j = i
        while j < len(u) and u[j] == u[i]:
            j += 1
        yield u[i] == "1", j - i
        i = j


def wav(score: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(samples(score).tobytes() if _little() else _swapped(samples(score)))
    return buf.getvalue()


def _little() -> bool:
    import sys

    return sys.byteorder == "little"


def _swapped(a: array) -> bytes:
    b = array("h", a)
    b.byteswap()
    return b.tobytes()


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
    if not _little():
        a.byteswap()
    return decode_samples(a)


def decode_samples(a) -> int:
    """Envelope detection: mean absolute value per 2 ms block, threshold at half the peak."""
    env = [sum(map(abs, a[i : i + BLOCK])) for i in range(0, len(a) - BLOCK + 1, BLOCK)]
    if not env or max(env) == 0:
        raise DecodeError("silence")
    threshold = max(env) / 2
    on = [e >= threshold for e in env]
    runs = [(tone, n * BLOCK) for tone, n in _runs_of_bools(on)]
    while runs and not runs[0][0]:
        runs.pop(0)
    while runs and not runs[-1][0]:
        runs.pop()
    if not runs:
        raise DecodeError("no tone")
    unit = min(n for tone, n in runs if tone)  # the shortest tone is a dot
    return _decode_runs(runs, unit=unit)


def _runs_of_bools(flags):
    i = 0
    while i < len(flags):
        j = i
        while j < len(flags) and flags[j] == flags[i]:
            j += 1
        yield flags[i], j - i
        i = j


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.morse.txt": morse_text(score) + "\n", f"{score}.units.txt": units(score) + "\n"}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {f"{score}.wav": wav(score)}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_text(morse_text(s)) == s
        assert decode_units(units(s)) == s
        assert decode_wav(wav(s)) == s
        n += 1
    return n
