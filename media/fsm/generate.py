"""Generate the strict C3L parser as a deterministic finite automaton in Graphviz DOT.

Usage: python media/fsm/generate.py [--check]

Writes c3l-parser.dot next to this file. With --check, writes nothing and exits
with 1 if the committed file differs from the generated one.

Edge labels are comma-separated character classes: a single character, or a
range such as 0-9. Any character with no edge from a state leads to an implicit
reject state, which is not drawn. The accepting state is drawn as a double circle.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# state name -> (description shown in the graph, [(label, target), ...])
# Valid numerators are 1 to 350, so the first digit decides what may follow:
#   1, 2   any digit may follow at each of the next two positions (100-299)
#   3      0-4 as second digit allows any third digit (300-349); 5 allows only 0 (350)
#   4-9    one more digit is allowed (40-99), never a third
STATES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "start": ("start", [("1-2", "one_low"), ("3", "one_three"), ("4-9", "one_high")]),
    "one_low": ("first digit 1 or 2", [("0-9", "two_free"), ("/", "slash")]),
    "one_three": ("first digit 3", [("0-4", "two_free"), ("5", "two_35"), ("6-9", "two_end"), ("/", "slash")]),
    "one_high": ("first digit 4 to 9", [("0-9", "two_end"), ("/", "slash")]),
    "two_free": ("second digit, a third digit may follow", [("0-9", "three"), ("/", "slash")]),
    "two_35": ("numerator 35", [("0", "three"), ("/", "slash")]),
    "two_end": ("second digit, no third digit may follow", [("/", "slash")]),
    "three": ("third digit", [("/", "slash")]),
    "slash": ("the slash", [("3", "den_3")]),
    "den_3": ("denominator 3", [("5", "den_35")]),
    "den_35": ("denominator 35", [("0", "accept")]),
    "accept": ("denominator 350, accept", []),
}
ACCEPTING = ("accept",)


def dot_text() -> str:
    lines = [
        "digraph c3l_parser {",
        "  rankdir=LR;",
        '  graph [fontname="Arimo, Arial, Helvetica, sans-serif", pad=0.3, nodesep=0.5, ranksep=0.7];',
        '  node [fontname="Arimo, Arial, Helvetica, sans-serif", fontsize=12, shape=circle, '
        'color="#111111", fontcolor="#111111", fillcolor="#ffffff", style=filled];',
        '  edge [fontname="Arimo, Arial, Helvetica, sans-serif", fontsize=12, '
        'color="#111111", fontcolor="#111111"];',
        "  entry [shape=point, width=0.1];",
        "  entry -> start;",
    ]
    for name, (description, _) in STATES.items():
        shape = "doublecircle" if name in ACCEPTING else "circle"
        lines.append(f'  {name} [shape={shape}, label="{name}", tooltip="{description}"];')
    for name, (_, edges) in STATES.items():
        for label, target in edges:
            lines.append(f'  {name} -> {target} [label="{label}"];')
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    text = dot_text()
    path = HERE / "c3l-parser.dot"
    if "--check" in argv:
        current = path.read_bytes().decode("utf-8") if path.exists() else None
        if current is None or current.replace("\r\n", "\n") != text:
            print("c3l-parser.dot is out of date", file=sys.stderr)
            return 1
        return 0
    path.write_bytes(text.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
