"""The serialization in numeral systems that Unicode encodes.

Each system writes the numerator and then the denominator 350 in its own
numerals, joined by the ASCII slash U+002F. Every reader is strict: it decodes
the numeral and accepts it only if re-encoding gives the same characters.
"""

from __future__ import annotations

from signals.common import SCORES, DecodeError, parse_text

import unicodedata


def _c(name: str) -> str:
    return unicodedata.lookup(name)


# ---- Babylonian sexagesimal cuneiform --------------------------------------
# Base 60. A place is 1 to 59 (tens signs, then units) or, for a zero place,
# the placeholder. Places are written most significant first, separated by a
# space. Signs: 1 = DISH, 2 = two DISH, 3 to 9 = the numeric signs THREE DISH
# to NINE DISH, 10 = CUNEIFORM SIGN U.
_CUN_ONE = "\U00012079"  # CUNEIFORM SIGN DISH
_CUN_TEN = "\U0001230B"  # CUNEIFORM SIGN U
_CUN_UNITS = {
    1: _CUN_ONE,
    2: _CUN_ONE * 2,
    **{d: chr(0x12408 + d - 3) for d in range(3, 10)},  # THREE DISH .. NINE DISH
}
_CUN_ZERO = "\U00012472"  # CUNEIFORM PUNCTUATION SIGN DIAGONAL COLON; Unicode has no zero sign, this is the stand-in
_CUN_PLACE_SEP = " "


def _cun_place(v: int) -> str:
    if v == 0:
        return _CUN_ZERO
    return _CUN_TEN * (v // 10) + (_CUN_UNITS[v % 10] if v % 10 else "")


def babylonian_encode(n: int) -> str:
    places = []
    while n:
        places.append(n % 60)
        n //= 60
    return _CUN_PLACE_SEP.join(_cun_place(p) for p in reversed(places))


def babylonian_decode(s: str) -> int:
    total = 0
    for place in s.split(_CUN_PLACE_SEP):
        if place == _CUN_ZERO:
            v = 0
        else:
            tens = len(place) - len(place.lstrip(_CUN_TEN))
            rest = place[tens:]
            v = 10 * tens
            if rest:
                for d, sign in sorted(_CUN_UNITS.items(), reverse=True):
                    if rest == sign:
                        v += d
                        break
                else:
                    raise DecodeError(f"bad cuneiform place: {place!r}")
        total = total * 60 + v
    if total == 0 or babylonian_encode(total) != s:
        raise DecodeError(f"not a canonical Babylonian numeral: {s!r}")
    return total


# ---- Egyptian hieroglyphic numerals ----------------------------------------
# Additive decimal. Hundreds, then tens, then units, each sign repeated.
_EGY = ((100, "\U00013362"), (10, "\U00013386"), (1, "\U000133E4"))  # V001, V020, Z001


def egyptian_encode(n: int) -> str:
    out = ""
    for value, sign in _EGY:
        out += sign * (n // value)
        n %= value
    return out


def egyptian_decode(s: str) -> int:
    signs = {sign: value for value, sign in _EGY}
    total = 0
    for ch in s:
        if ch not in signs:
            raise DecodeError(f"not an Egyptian numeral sign: {ch!r}")
        total += signs[ch]
    if total == 0 or egyptian_encode(total) != s:
        raise DecodeError(f"not a canonical Egyptian numeral: {s!r}")
    return total


# ---- Mayan numerals --------------------------------------------------------
# Base 20, one code point per place (U+1D2E0 is 0, U+1D2F3 is 19), most
# significant place first.
def mayan_encode(n: int) -> str:
    places = []
    while n:
        places.append(n % 20)
        n //= 20
    return "".join(chr(0x1D2E0 + p) for p in reversed(places))


def mayan_decode(s: str) -> int:
    total = 0
    for ch in s:
        if not 0x1D2E0 <= ord(ch) <= 0x1D2F3:
            raise DecodeError(f"not a Mayan numeral: {ch!r}")
        total = total * 20 + ord(ch) - 0x1D2E0
    if total == 0 or mayan_encode(total) != s:
        raise DecodeError(f"not a canonical Mayan numeral: {s!r}")
    return total


# ---- Counting rods ---------------------------------------------------------
# Decimal, positional. The units place and every second place after it use the
# UNIT DIGIT signs (U+1D360 to U+1D368, vertical rods); the tens place and
# every second place after it use the TENS DIGIT signs (U+1D369 to U+1D371,
# horizontal rods). An empty place is U+3007, the ideographic zero.
_ROD_ZERO = "〇"


def rods_encode(n: int) -> str:
    digits = str(n)[::-1]
    out = []
    for i, d in enumerate(digits):
        v = int(d)
        if v == 0:
            out.append(_ROD_ZERO)
        else:
            out.append(chr((0x1D360 if i % 2 == 0 else 0x1D369) + v - 1))
    return "".join(reversed(out))


def rods_decode(s: str) -> int:
    total = 0
    for i, ch in enumerate(reversed(s)):
        if ch == _ROD_ZERO:
            v = 0
        else:
            base = 0x1D360 if i % 2 == 0 else 0x1D369
            if not base <= ord(ch) <= base + 8:
                raise DecodeError(f"counting rod out of place: {ch!r}")
            v = ord(ch) - base + 1
        total += v * 10**i
    if total == 0 or rods_encode(total) != s:
        raise DecodeError(f"not a canonical counting rod numeral: {s!r}")
    return total


# ---- Greek (Ionic, alphabetic) numerals ------------------------------------
_GREEK = (
    (900, "ϡ"), (800, "ω"), (700, "ψ"), (600, "χ"), (500, "φ"),
    (400, "υ"), (300, "τ"), (200, "σ"), (100, "ρ"),
    (90, "ϙ"), (80, "π"), (70, "ο"), (60, "ξ"), (50, "ν"),
    (40, "μ"), (30, "λ"), (20, "κ"), (10, "ι"),
    (9, "θ"), (8, "η"), (7, "ζ"), (6, "ϛ"), (5, "ε"),
    (4, "δ"), (3, "γ"), (2, "β"), (1, "α"),
)
_KERAIA = "ʹ"  # GREEK NUMERAL SIGN, follows the letters


def greek_encode(n: int) -> str:
    out = ""
    for value, letter in _GREEK:
        if n >= value:
            out += letter
            n -= value
    return out + _KERAIA


def greek_decode(s: str) -> int:
    if not s.endswith(_KERAIA):
        raise DecodeError(f"missing numeral sign: {s!r}")
    letters = {letter: value for value, letter in _GREEK}
    total = 0
    for ch in s[:-1]:
        if ch not in letters:
            raise DecodeError(f"not a Greek numeral letter: {ch!r}")
        total += letters[ch]
    if total == 0 or greek_encode(total) != s:
        raise DecodeError(f"not a canonical Greek numeral: {s!r}")
    return total


# ---- Suzhou (Hangzhou) numerals --------------------------------------------
# Decimal, positional. 1 to 9 are U+3021 to U+3029, 0 is U+3007. The digits
# 1, 2 and 3 are written in the horizontal form (U+4E00, U+4E8C, U+4E09) when
# the digit before them is a vertical 1, 2 or 3, so that neighbours do not run
# together.
_SZ_VERT = {d: chr(0x3020 + d) for d in range(1, 10)}
_SZ_HORIZ = {1: "一", 2: "二", 3: "三"}
_SZ_ZERO = "〇"


def suzhou_encode(n: int) -> str:
    out = []
    prev_vertical_small = False
    for ch in str(n):
        d = int(ch)
        if d == 0:
            out.append(_SZ_ZERO)
            prev_vertical_small = False
        elif d <= 3 and prev_vertical_small:
            out.append(_SZ_HORIZ[d])
            prev_vertical_small = False
        else:
            out.append(_SZ_VERT[d])
            prev_vertical_small = d <= 3
    return "".join(out)


def suzhou_decode(s: str) -> int:
    lookup = {v: d for d, v in _SZ_VERT.items()}
    lookup.update({v: d for d, v in _SZ_HORIZ.items()})
    lookup[_SZ_ZERO] = 0
    total = 0
    for ch in s:
        if ch not in lookup:
            raise DecodeError(f"not a Suzhou numeral: {ch!r}")
        total = total * 10 + lookup[ch]
    if total == 0 or suzhou_encode(total) != s:
        raise DecodeError(f"not a canonical Suzhou numeral: {s!r}")
    return total


SYSTEMS = {
    "babylonian": (babylonian_encode, babylonian_decode),
    "egyptian": (egyptian_encode, egyptian_decode),
    "mayan": (mayan_encode, mayan_decode),
    "rods": (rods_encode, rods_decode),
    "greek": (greek_encode, greek_decode),
    "suzhou": (suzhou_encode, suzhou_decode),
}


def encode(system: str, score: int) -> str:
    enc = SYSTEMS[system][0]
    return f"{enc(score)}/{enc(350)}"


def decode(system: str, s: str) -> int:
    enc, dec = SYSTEMS[system]
    if s.count("/") != 1:
        raise DecodeError(f"expected one '/': {s!r}")
    num, den = s.split("/")
    if den != enc(350):
        raise DecodeError(f"denominator must be exactly {enc(350)!r}: {s!r}")
    return parse_text(f"{dec(num)}/350")


def code_points(system: str, score: int) -> str:
    return " ".join(f"U+{ord(c):04X}" for c in encode(system, score))


def text_artifacts(score: int) -> dict[str, str]:
    files = {}
    for system in SYSTEMS:
        files[f"{score}.{system}.txt"] = encode(system, score) + "\n"
        files[f"{score}.{system}.codepoints.txt"] = code_points(system, score) + "\n"
    return files


def binary_artifacts(score: int) -> dict[str, bytes]:
    return {}


def verify() -> int:
    n = 0
    for s in SCORES:
        for system in SYSTEMS:
            assert decode(system, encode(system, s)) == s, (system, s)
        n += 1
    return n
