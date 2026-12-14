"""DTMF telephone tones (ITU-T Recommendation Q.23).

The keys are the serialization and its check digit, with the slash sent as the
star key. Each key is two sine tones, one from the row group and one from the
column group, 50 ms on and 50 ms off, 100 ms of silence before and after. The
WAV file is mono, 16-bit, 8000 Hz. The same signal at 22050 Hz as raw
little-endian 16-bit samples is the input format of multimon-ng.
"""

from __future__ import annotations

import io
import math
import sys
import wave
from array import array

from signals.common import SCORES, DecodeError, frame, unframe

ROWS = (697, 770, 852, 941)
COLS = (1209, 1336, 1477, 1633)
KEYS = ("123A", "456B", "789C", "*0#D")
KEY_FREQS = {k: (ROWS[r], COLS[c]) for r, row in enumerate(KEYS) for c, k in enumerate(row)}
_BY_FREQS = {v: k for k, v in KEY_FREQS.items()}

RATE = 8000
TONE_S = 0.050
GAP_S = 0.050
PAD_S = 0.100
AMPLITUDE = 0.4  # per tone, so the sum stays below 0.8 of full scale
BLOCK_S = 0.005


def keys(score: int) -> str:
    return frame(score).replace("/", "*")


def decode_keys(s: str) -> int:
    if "/" in s:
        raise DecodeError("the slash is the star key")
    return unframe(s.replace("*", "/"))


def samples(score: int, rate: int = RATE) -> array:
    tone_n, gap_n, pad_n = round(TONE_S * rate), round(GAP_S * rate), round(PAD_S * rate)
    out = array("h", [0] * pad_n)
    for i, k in enumerate(keys(score)):
        f1, f2 = KEY_FREQS[k]
        for n in range(tone_n):
            t = n / rate
            out.append(round(32767 * AMPLITUDE * (math.sin(2 * math.pi * f1 * t) + math.sin(2 * math.pi * f2 * t))))
        out.extend([0] * (gap_n if i < len(keys(score)) - 1 else pad_n))
    return out


def _bytes(a: array) -> bytes:
    if sys.byteorder == "big":
        a = array("h", a)
        a.byteswap()
    return a.tobytes()


def wav(score: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(_bytes(samples(score)))
    return buf.getvalue()


def raw_22050(score: int) -> bytes:
    return _bytes(samples(score, 22050))


def goertzel_power(block, freq: int, rate: int) -> float:
    coeff = 2 * math.cos(2 * math.pi * freq / rate)
    s1 = s2 = 0.0
    for x in block:
        s1, s2 = x + coeff * s1 - s2, s1
    return s1 * s1 + s2 * s2 - coeff * s1 * s2


def decode_wav(data: bytes) -> int:
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            rate = w.getframerate()
            if (w.getnchannels(), w.getsampwidth()) != (1, 2):
                raise DecodeError("expected mono, 16-bit")
            raw = w.readframes(w.getnframes())
    except (wave.Error, EOFError) as exc:
        raise DecodeError(f"not a WAV file: {exc}") from None
    a = array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()
    return decode_samples(a, rate)


def decode_samples(a, rate: int = RATE) -> int:
    block = max(1, round(BLOCK_S * rate))
    env = [sum(map(abs, a[i : i + block])) for i in range(0, len(a) - block + 1, block)]
    if not env or max(env) == 0:
        raise DecodeError("silence")
    threshold = max(env) / 3
    bursts = []  # (start sample, end sample)
    start = None
    for i, e in enumerate(env + [0]):
        if e >= threshold and start is None:
            start = i
        elif e < threshold and start is not None:
            bursts.append((start * block, i * block))
            start = None
    chars = ""
    for s, e in bursts:
        if not 0.040 * rate <= e - s <= 0.060 * rate:
            raise DecodeError("tone burst of the wrong length")
        trim = (e - s) // 5
        part = a[s + trim : e - trim]
        rows = [goertzel_power(part, f, rate) for f in ROWS]
        cols = [goertzel_power(part, f, rate) for f in COLS]
        r, c = max(range(4), key=rows.__getitem__), max(range(4), key=cols.__getitem__)
        others = [p for i, p in enumerate(rows) if i != r] + [p for i, p in enumerate(cols) if i != c]
        weaker = min(rows[r], cols[c])
        if max(others) * 20 > weaker or max(rows[r], cols[c]) > 6 * weaker:
            raise DecodeError("not a clean pair of tones")
        chars += _BY_FREQS[(ROWS[r], COLS[c])]
    return decode_keys(chars)


def text_artifacts(score: int) -> dict[str, str]:
    return {f"{score}.txt": keys(score) + "\n"}


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {f"{score}.wav": wav(score), f"{score}.22050.raw": raw_22050(score)}


def verify() -> int:
    n = 0
    for s in SCORES:
        assert decode_keys(keys(s)) == s
        assert decode_wav(wav(s)) == s
        n += 1
    return n
