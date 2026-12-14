"""Generate three programs that read a C3L score and print its band.

Usage: python media/esolang/generate.py [--check]

Writes band.bf (Brainfuck), band.spl (Shakespeare Programming Language) and
band.i (INTERCAL) next to this file. With --check, writes nothing and exits
with 1 if a committed file differs from the generated one.

Input and output of the programs:
  band.bf, band.spl   stdin: the score in decimal digits and a line feed, such as "267\\n".
  band.i              stdin: the score as spelled digits and a line feed, such as "TWO SIX SEVEN\\n".
  All three           stdout: the band name and a line feed, such as "Good\\n".
Behaviour on input that is not a score from 1 to 350 is not defined.

The decisions are made from c3l.band, so the programs follow the reference
implementation. Only the encoding into each language is written here.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402


def band_index(n: int) -> int:
    """1 to 5, from c3l.band. Values outside 1..350 take the nearest valid score's band."""
    return c3l.BANDS.index(c3l.band(min(max(n, 1), c3l.MAX_SCORE))) + 1


# ---------------------------------------------------------------- Brainfuck

class _Brainfuck:
    """Emits Brainfuck with a tracked pointer. Cells are 8 bits, as in the beef interpreter."""

    A, B, C, X, R = 0, 1, 2, 3, 4  # hundreds, tens, ones, input, result
    FA, TA, FB, TB, FC, TC, FR, TR, T1, T2, P = 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

    def __init__(self) -> None:
        self.out: list[str] = []
        self.ptr = 0

    def at(self, cell: int) -> None:
        self.out.append((">" if cell > self.ptr else "<") * abs(cell - self.ptr))
        self.ptr = cell

    def add(self, cell: int, n: int) -> None:
        self.at(cell)
        self.out.append(("+" if n > 0 else "-") * abs(n))

    def clear(self, cell: int) -> None:
        self.at(cell)
        self.out.append("[-]")

    def loop(self, cell: int, body) -> None:
        self.at(cell)
        self.out.append("[")
        body()
        self.at(cell)  # a loop body must end on the loop cell
        self.out.append("]")

    def move(self, src: int, dst: int) -> None:
        """Add src into dst and zero src."""
        self.loop(src, lambda: (self.add(src, -1), self.add(dst, 1)))

    def read(self) -> None:
        self.at(self.X)
        self.out.append(",")

    def switch(self, x: int, f: int, t: int, maxv: int, bodies: dict) -> None:
        """Run bodies[v] when cell x holds v (0..maxv). Destroys x. f and t are scratch cells."""
        self.clear(f)
        self.add(f, 1)
        for v in range(maxv + 1):
            self.clear(t)
            self.add(t, 1)
            self.clear(self.T1)
            self.clear(self.T2)
            self.loop(x, lambda: (self.add(self.T1, 1), self.add(self.T2, 1), self.add(x, -1)))
            self.move(self.T2, x)
            self.loop(self.T1, lambda: (self.add(t, -1), self.add(x, -1), self.clear(self.T1)))
            if v in bodies:
                def run(v=v):
                    self.loop(f, lambda: (bodies[v](), self.add(f, -1)))
                    self.add(t, -1)
                self.loop(t, run)

    def print_text(self, text: str) -> None:
        self.clear(self.P)
        current = 0
        for ch in text:
            self.add(self.P, ord(ch) - current)
            self.out.append(".")
            current = ord(ch)


def brainfuck_source() -> str:
    bf = _Brainfuck()

    def value(a: int, b: int, c: int) -> int:
        return band_index(100 * a + 10 * b + c)

    def leaf(k: int):
        return lambda: bf.add(bf.R, k)

    def by_c(a: int, b: int):
        values = {value(a, b, c) for c in range(10)}
        if len(values) == 1:
            return leaf(values.pop())
        return lambda: bf.switch(bf.C, bf.FC, bf.TC, 9, {c: leaf(value(a, b, c)) for c in range(10)})

    def by_b(a: int):
        values = {value(a, b, c) for b in range(10) for c in range(10)}
        if len(values) == 1:
            return leaf(values.pop())
        return lambda: bf.switch(bf.B, bf.FB, bf.TB, 9, {b: by_c(a, b) for b in range(10)})

    # Read digits until a line feed, shifting them left so they end up right-aligned in A, B, C.
    bf.read()
    bf.add(bf.X, -10)

    def take() -> None:
        bf.add(bf.X, 10 - 48)
        bf.clear(bf.A)
        bf.move(bf.B, bf.A)
        bf.move(bf.C, bf.B)
        bf.move(bf.X, bf.C)
        bf.read()
        bf.add(bf.X, -10)

    bf.loop(bf.X, take)

    # Choose the band index from the digits, then print the name from the index.
    bf.switch(bf.A, bf.FA, bf.TA, 3, {a: by_b(a) for a in range(4)})
    names = {i + 1: (lambda name=name: bf.print_text(name + "\n")) for i, name in enumerate(c3l.BANDS)}
    bf.switch(bf.R, bf.FR, bf.TR, 5, names)
    return "".join(bf.out) + "\n"


# ---------------------------------------------------------------- Shakespeare

def _spl_number(n: int) -> str:
    """A noun-phrase expression for a positive integer: 1 is an animal, twice doubles."""
    if n == 1:
        return "an animal"
    half, odd = divmod(n, 2)
    doubled = f"twice {_spl_number(half)}"
    return f"the sum of {doubled} and an animal" if odd else doubled


def _roman(n: int) -> str:
    return ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII")[n]


def shakespeare_source() -> str:
    lines = [
        "Band of a C3L score.",
        "",
        "Romeo, the reader of the score.",
        "Juliet, the holder of the score.",
        "",
        "Act I: The score.",
        "",
        "Scene I: Reading the score.",
        "",
        "[Enter Romeo and Juliet]",
        "",
        "Romeo:",
        " Listen to your heart.",
    ]
    # Band k ends at 70k, so the score is in band k+1 when it is below 70k + 1.
    for k in range(1, 5):
        lines.append(
            f" Art thou worse than {_spl_number(70 * k + 1)}? If so, let us proceed to scene {_roman(k + 1)}."
        )
    lines.append(f" Let us proceed to scene {_roman(6)}.")
    for index, name in enumerate(c3l.BANDS):
        lines += ["", f"Scene {_roman(index + 2)}: {name}.", "", "Romeo:"]
        for ch in name + "\n":
            lines.append(f" You are {_spl_number(ord(ch))}. Speak your mind.")
        lines.append(f" Let us proceed to scene {_roman(7)}.")
    lines += ["", "Scene VII: The end.", "", "[Exeunt]"]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- INTERCAL

def _reverse_bits(value: int) -> int:
    return int(f"{value:08b}"[::-1], 2)


def _text_elements(text: str) -> list[int]:
    """Array elements that print text under the INTERCAL Turing text model."""
    out, previous = [], 0
    for ch in text:
        current = _reverse_bits(ord(ch))
        out.append((previous - current) % 256)
        previous = current
    return out


def intercal_source() -> str:
    """Table lookup of the band, then one READ OUT statement per band.

    The table ,1 maps each score to a 5-bit mask with a 1 for every band except
    the score's own. The five READ OUT statements, labelled 11 to 15, are
    abstained from by that mask, so only the one for the score's band runs.
    """
    statements: list[str] = []

    def do(text: str) -> None:
        statements.append(text)

    do(f"DO ,1 <- #{c3l.MAX_SCORE}")
    for n in range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1):
        mask = 31 ^ (1 << (band_index(n) - 1))
        do(f"DO ,1 SUB #{n} <- #{mask}")
    for index, name in enumerate(c3l.BANDS):
        elements = _text_elements(name + "\n")
        do(f"DO ,{index + 2} <- #{len(elements)}")
        for position, element in enumerate(elements, start=1):
            do(f"DO ,{index + 2} SUB #{position} <- #{element}")
    do("DO WRITE IN .1")
    do("DO .2 <- ,1 SUB .1")
    for index in range(5):
        do(f"DO ABSTAIN .2~#{1 << index} FROM ({11 + index})")
    labelled = [f"({11 + index}) DO READ OUT ,{index + 2}" for index in range(5)]

    lines = []
    for number, text in enumerate(statements):
        lines.append(("PLEASE " if number % 4 == 3 else "") + text)
    # The labelled statements are written plainly, then the program ends.
    lines += labelled
    lines.append("PLEASE GIVE UP")
    return "\n".join(lines) + "\n"


OUTPUTS = {
    "band.bf": brainfuck_source,
    "band.spl": shakespeare_source,
    "band.i": intercal_source,
}


def main(argv: list[str]) -> int:
    stale = False
    for name, build in OUTPUTS.items():
        content = build()
        path = HERE / name
        if "--check" in argv:
            current = path.read_bytes().decode("utf-8") if path.exists() else None
            if current is None or current.replace("\r\n", "\n") != content:
                print(f"{name} is out of date", file=sys.stderr)
                stale = True
        else:
            path.write_bytes(content.encode("utf-8"))
    return 1 if stale else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
