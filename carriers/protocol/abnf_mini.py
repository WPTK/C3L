"""A small ABNF (RFC 5234) to regular expression translator, standard library only.

It supports the subset the C3L grammars use: rule references, quoted strings (case-insensitive),
%x values, ranges and concatenations, "/" alternatives, groups, optional parts, repetition (n*m),
and the core rules DIGIT, ALPHA and SP. Anything else raises ValueError.
"""

from __future__ import annotations

import re

CORE = {"DIGIT": "[0-9]", "ALPHA": "[A-Za-z]", "SP": " ", "HEXDIG": "[0-9A-Fa-f]"}
_TOKEN = re.compile(
    r'\s*(?:(?P<str>(?:%[si])?"[^"]*")|(?P<hex>%x[0-9A-Fa-f]+(?:-[0-9A-Fa-f]+|(?:\.[0-9A-Fa-f]+)*))'
    r"|(?P<rep>[0-9]*\*[0-9]*|[0-9]+)(?=[\w\"%(\[])|(?P<name>[A-Za-z][A-Za-z0-9-]*)|(?P<sym>[()\[\]/]))"
)


def _strip_comment(line: str) -> str:
    inside = False
    for i, ch in enumerate(line):
        if ch == '"':
            inside = not inside
        elif ch == ";" and not inside:
            return line[:i]
    return line


def read_rules(text: str) -> dict[str, str]:
    """Split ABNF text into {rule name: body}, joining continuation lines and dropping comments."""
    rules: dict[str, str] = {}
    current = None
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = _strip_comment(raw)
        if not line.strip():
            continue
        m = re.match(r"([A-Za-z][A-Za-z0-9-]*)\s*=\s*(.*)", line)
        if m and not line[0].isspace():
            current = m.group(1)
            rules[current] = m.group(2).strip()
        elif current:
            rules[current] += " " + line.strip()
    return rules


class _Parser:
    def __init__(self, body: str, rules: dict[str, str], cache: dict[str, str]):
        self.tokens = []
        pos = 0
        body = body.strip()
        while pos < len(body):
            m = _TOKEN.match(body, pos)
            if not m or m.end() == pos:
                raise ValueError(f"cannot read ABNF at {body[pos:]!r}")
            self.tokens.append((m.lastgroup, m.group(m.lastgroup)))
            pos = m.end()
        self.i = 0
        self.rules, self.cache = rules, cache

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else (None, None)

    def alternation(self) -> str:
        parts = [self.concatenation()]
        while self.peek() == ("sym", "/"):
            self.i += 1
            parts.append(self.concatenation())
        return "(?:" + "|".join(parts) + ")" if len(parts) > 1 else parts[0]

    def concatenation(self) -> str:
        out = []
        while self.peek()[0] is not None and self.peek() not in (("sym", "/"), ("sym", ")"), ("sym", "]")):
            out.append(self.repetition())
        return "".join(out)

    def repetition(self) -> str:
        kind, value = self.peek()
        quant = ""
        if kind == "rep":
            self.i += 1
            if "*" in value:
                lo, hi = value.split("*")
                quant = "{%s,%s}" % (lo or "0", hi)
            else:
                quant = "{%s}" % value
        return self.element() + quant

    def element(self) -> str:
        kind, value = self.peek()
        self.i += 1
        if kind == "str" and value.startswith("%s"):  # RFC 7405 case-sensitive string
            return re.escape(value[3:-1])
        if kind == "str":
            value = value[3:-1].join('""') if value.startswith("%i") else value
            return "".join(f"[{c.lower()}{c.upper()}]" if c.isalpha() else re.escape(c) for c in value[1:-1])
        if kind == "hex":
            body = value[2:]
            if "-" in body:
                lo, hi = body.split("-")
                return "[\\x%02x-\\x%02x]" % (int(lo, 16), int(hi, 16))
            return "".join("\\x%02x" % int(h, 16) for h in body.split("."))
        if kind == "name":
            return CORE.get(value) or self.rule(value)
        if (kind, value) == ("sym", "("):
            inner = self.alternation()
            assert self.peek() == ("sym", ")")
            self.i += 1
            return "(?:" + inner + ")"
        if (kind, value) == ("sym", "["):
            inner = self.alternation()
            assert self.peek() == ("sym", "]")
            self.i += 1
            return "(?:" + inner + ")?"
        raise ValueError(f"unexpected {value!r}")

    def rule(self, name: str) -> str:
        if name not in self.cache:
            if name not in self.rules:
                raise ValueError(f"undefined rule {name}")
            p = _Parser(self.rules[name], self.rules, self.cache)
            self.cache[name] = "(?:" + p.alternation() + ")"
        return self.cache[name]


def to_regex(text: str, start: str) -> re.Pattern:
    """Compile the ABNF rule `start` of `text` into a regular expression for fullmatch()."""
    rules = read_rules(text)
    return re.compile(_Parser(f"{start}", rules, {}).alternation())
