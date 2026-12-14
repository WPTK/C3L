"""Pure-Python parsers for the C3L protocol carriers (standard library plus c3l only).

Every parser is strict and raises c3l.C3LError on bad input. The CI checks in
scripts/check_carriers.sh compare these parsers with real third-party libraries.
"""

from __future__ import annotations

import re
from fractions import Fraction

import c3l

_INT = re.compile(r"[0-9]{1,15}\Z")
_TOKEN = re.compile(r"[A-Za-z*][A-Za-z0-9!#$%&'*+\-.^_`|~:/]*\Z")


def parse_header(value: str) -> tuple[int, str | None]:
    """Parse a C3L-Score field value: an sf-integer in 1..350, optional band=<token>.

    Returns (score, band or None). Other well-formed parameters are ignored; a
    band parameter must name the band of the score.
    """
    if not isinstance(value, str):
        raise c3l.C3LError("not a string")
    value = value.strip(" ")  # RFC 8941 section 4.2: leading and trailing SP are discarded
    if value == "":
        raise c3l.C3LError("empty")
    head, *params = value.split(";")
    if not _INT.match(head):
        raise c3l.C3LError(f"not a non-negative sf-integer: {head!r}")
    score = c3l.validate(int(head))
    band = None
    for p in params:
        p = p.lstrip(" ")
        key, eq, val = p.partition("=")
        if not re.fullmatch(r"[a-z*][a-z0-9_\-.*]*", key):
            raise c3l.C3LError(f"bad parameter key: {key!r}")
        if key == "band":  # a repeated key keeps its last value, as in RFC 8941
            if not eq or not _TOKEN.match(val):
                raise c3l.C3LError("band must be a token")
            band = val
        elif eq and val == "":
            raise c3l.C3LError("empty parameter value")
    if band is not None and band != c3l.band(score):
        raise c3l.C3LError("band does not match score")
    return score, band


def format_header(score: int, with_band: bool = True) -> str:
    text = str(c3l.validate(score))
    return f"{text};band={c3l.band(score)}" if with_band else text


_URI = re.compile(r"[cC]3[lL]:([0-9]+)\Z")


def parse_uri(uri: str) -> int:
    """Parse c3l:<score>. The scheme is case-insensitive; nothing else is allowed."""
    m = _URI.match(uri) if isinstance(uri, str) else None
    if not m:
        raise c3l.C3LError(f"not a c3l URI: {uri!r}")
    return c3l.parse(m.group(1) + "/350")


def format_uri(score: int) -> str:
    return f"c3l:{c3l.validate(score)}"


_TXT = re.compile(r"v=C3L1; score=([^;]*)(?:; band=([A-Za-z]+))?\Z")


def parse_txt(text: str) -> tuple[int, str | None]:
    """Parse a DNS TXT value: 'v=C3L1; score=N/350' with optional '; band=Name'."""
    m = _TXT.match(text) if isinstance(text, str) else None
    if not m:
        raise c3l.C3LError(f"not a C3L TXT value: {text!r}")
    score = c3l.parse(m.group(1))
    band = m.group(2)
    if band is not None and band != c3l.band(score):
        raise c3l.C3LError("band does not match score")
    return score, band


def format_txt(score: int, with_band: bool = False) -> str:
    out = f"v=C3L1; score={c3l.serialize(score)}"
    return out + f"; band={c3l.band(score)}" if with_band else out


def check_record(record: object) -> bool:
    """True if a dict meets schema/c3l-record.schema.json (hand-written equivalent)."""
    allowed = {"title", "score", "serialized", "band", "authors", "dates", "review"}
    if not isinstance(record, dict) or not set(record) <= allowed:
        return False
    if not isinstance(record.get("title"), str) or not record["title"]:
        return False
    score = record.get("score")
    if not c3l.is_valid(score):
        return False
    if "serialized" in record and record["serialized"] != c3l.serialize(score):
        return False
    if "band" in record and record["band"] != c3l.band(score):
        return False
    return True


def parse_trailer(message: str) -> int:
    """Find the one C3L-Score trailer in the last paragraph of a commit message or note.

    The message needs a subject paragraph before the trailer paragraph.
    """
    paragraphs = [p for p in message.strip("\n").split("\n\n") if p.strip()]
    if len(paragraphs) < 2:  # the first paragraph is the subject, as for git interpret-trailers
        raise c3l.C3LError("no trailer block")
    found = []
    for line in paragraphs[-1].split("\n"):
        key, sep, val = line.partition(": ")
        if sep and key.lower() == "c3l-score":
            found.append(val)
    if len(found) != 1:
        raise c3l.C3LError("expected exactly one C3L-Score trailer")
    return c3l.parse(found[0])


_ICAL = re.compile(r"X-C3L-SCORE(?:;[^:]*)?:(.*)\Z", re.I)


def parse_ical_value(text: str) -> int:
    """Value of the single X-C3L-SCORE property in iCalendar or vCard text (unfolds lines)."""
    unfolded = re.sub(r"\r?\n[ \t]", "", text)
    values = []
    for line in unfolded.split("\n"):
        m = _ICAL.match(line.rstrip("\r"))
        if m:
            values.append(m.group(1))
    if len(values) != 1:
        raise c3l.C3LError("expected exactly one X-C3L-SCORE property")
    return c3l.parse(values[0])


def xmp_rating(score: int) -> str:
    """xmp:Rating value: the half-star value, floored at 0.5, written with one decimal."""
    value = max(Fraction(1, 2), c3l.half_stars(score))
    return c3l.to_fixed(value, 1)
