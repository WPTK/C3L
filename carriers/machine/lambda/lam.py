"""Untyped lambda calculus for C3L: a parser for c3l.lambda, a normal-order reducer, and a closure evaluator.

Standard library only. Terms are de Bruijn tuples with a cached "free variable level" (0 for a closed term):
    variable    (0, index, level)
    abstraction (1, body, level)
    application (2, function, argument, level)

Two ways to run a definition, both in this file:
  * normal_form(term): leftmost-outermost beta reduction to normal form. This is lambda calculus itself.
  * evaluate(term): translation to Python closures (call by value). Same result on these terms, much faster,
    but it relies on Python, so it is stated as a translation, not as a reduction.
"""

from __future__ import annotations

import re
import sys

sys.setrecursionlimit(1_000_000)


def var(i):
    return (0, i, i + 1)


def lam(body):
    return (1, body, max(0, body[-1] - 1))


def app(f, x):
    return (2, f, x, max(f[-1], x[-1]))


def church(n: int):
    """The Church numeral n: \\f x. f (f (... (f x)))."""
    body = var(0)
    for _ in range(n):
        body = app(var(1), body)
    return lam(lam(body))


# ---------------------------------------------------------------- parsing

_TOKEN = re.compile(r"\s*(?:(?P<lam>\\)|(?P<dot>\.)|(?P<open>\()|(?P<close>\))|(?P<num>[0-9]+)|(?P<name>[A-Za-z_][A-Za-z0-9_']*))")


def _tokens(text: str):
    pos, out = 0, []
    text = text.rstrip()
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"cannot read {text[pos:pos + 20]!r}")
        out.append((m.lastgroup, m.group(m.lastgroup)))
        pos = m.end()
    return out


class _Parser:
    def __init__(self, tokens, defs):
        self.t, self.i, self.defs = tokens, 0, defs

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def term(self, bound):
        kind, _ = self.peek()
        if kind == "lam":
            self.i += 1
            names = []
            while self.peek()[0] == "name":
                names.append(self.t[self.i][1])
                self.i += 1
            if not names or self.peek()[0] != "dot":
                raise ValueError("bad abstraction")
            self.i += 1
            body = self.term(tuple(reversed(names)) + bound)
            for _ in names:
                body = lam(body)
            return body
        items = []
        while self.peek()[0] in ("open", "num", "name", "lam"):
            if self.peek()[0] == "lam":
                items.append(self.term(bound))
                break
            items.append(self.atom(bound))
        if not items:
            raise ValueError("empty term")
        result = items[0]
        for x in items[1:]:
            result = app(result, x)
        return result

    def atom(self, bound):
        kind, value = self.t[self.i]
        self.i += 1
        if kind == "num":
            return church(int(value))
        if kind == "name":
            if value in bound:
                return var(bound.index(value))
            if value in self.defs:
                return self.defs[value]  # a closed term, valid at any depth
            raise ValueError(f"unknown name {value!r}")
        if kind == "open":
            inner = self.term(bound)
            if self.peek()[0] != "close":
                raise ValueError("missing )")
            self.i += 1
            return inner
        raise ValueError(f"unexpected {value!r}")


def parse_definitions(text: str) -> dict:
    """Parse 'name = term' definitions (indented lines continue the previous one, # starts a comment).

    Returns {name: closed term}, later definitions may use earlier names, which are expanded in place.
    """
    items, current = [], None
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line[0].isspace() and current is not None:
            items[-1] += " " + line.strip()
        else:
            items.append(line.strip())
            current = True
    defs: dict = {}
    for item in items:
        name, eq, rest = item.partition("=")
        name = name.strip()
        if not eq or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", name):
            raise ValueError(f"bad definition: {item!r}")
        parser = _Parser(_tokens(rest), defs)
        term = parser.term(())
        if parser.i != len(parser.t):
            raise ValueError(f"trailing text in definition of {name}")
        if term[-1] != 0:
            raise ValueError(f"{name} is not closed")
        defs[name] = term
    return defs


# ---------------------------------------------------------------- normal-order reduction


def _shift(t, d, c):
    if t[-1] <= c:
        return t
    if t[0] == 0:
        return var(t[1] + d)
    if t[0] == 1:
        return lam(_shift(t[1], d, c + 1))
    return app(_shift(t[1], d, c), _shift(t[2], d, c))


def _sub(t, j, s):
    """Replace variable j by s (shifted up by j) and lower the variables above j by one."""
    if t[-1] <= j:
        return t
    if t[0] == 0:
        return _shift(s, j, 0) if t[1] == j else var(t[1] - 1)
    if t[0] == 1:
        return lam(_sub(t[1], j + 1, s))
    return app(_sub(t[1], j, s), _sub(t[2], j, s))


def whnf(t, counter=None):
    """Weak head normal form, leftmost-outermost. counter, a one-item list, counts beta steps."""
    while t[0] == 2:
        head = whnf(t[1], counter)
        if head[0] == 1:
            if counter is not None:
                counter[0] += 1
            t = _sub(head[1], 0, t[2])
        else:
            return app(head, t[2]) if head is not t[1] else t
    return t


def normal_form(t, counter=None):
    """Full normal form by normal-order reduction (the term is reduced under lambdas too)."""
    t = whnf(t, counter)
    if t[0] == 1:
        return lam(normal_form(t[1], counter))
    if t[0] == 2:
        return app(normal_form(t[1], counter), normal_form(t[2], counter))
    return t


def decode_church(t):
    """The n of a normal form \\f x. f^n x, or None if the term is not a Church numeral."""
    if t[0] != 1 or t[1][0] != 1:
        return None
    body, n = t[1][1], 0
    while body[0] == 2 and body[1] == var(1):
        body, n = body[2], n + 1
    return n if body == var(0) else None


# ---------------------------------------------------------------- closure evaluation


def evaluate(t, env=()):
    """Evaluate a term by translating it to Python closures, call by value."""
    if t[0] == 0:
        return env[t[1]]
    if t[0] == 1:
        body = t[1]
        return lambda x: evaluate(body, (x,) + env)
    return evaluate(t[1], env)(evaluate(t[2], env))


def decode_python_church(value):
    return value(lambda k: k + 1)(0)
