"""Load the DOT automaton and run strings through it.

Usage: python media/fsm/walk.py [--dot FILE] [--exhaustive]

The walker reads only the DOT file: it does not import the generator. It runs
every parse vector through the automaton and compares the verdict with the
vector. With --exhaustive it also compares the automaton with c3l.parse on
every string of up to 5 characters over the alphabet 0-9 and "/", and on all
350 valid serializations.
"""

from __future__ import annotations

import itertools
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

NODE = re.compile(r"^\s*(\w+)\s*\[(.*)\];\s*$")
EDGE = re.compile(r'^\s*(\w+)\s*->\s*(\w+)\s*(?:\[label="([^"]*)"\])?;\s*$')


def expand(label: str) -> set[str]:
    """Expand a label such as "0-4,/" into the set of characters it names."""
    chars: set[str] = set()
    for item in label.split(","):
        if len(item) == 3 and item[1] == "-":
            chars.update(chr(c) for c in range(ord(item[0]), ord(item[2]) + 1))
        elif len(item) == 1:
            chars.add(item)
        else:
            raise ValueError(f"bad character class: {item!r}")
    return chars


class Automaton:
    def __init__(self, dot: str):
        self.start = None
        self.accepting: set[str] = set()
        self.table: dict[tuple[str, str], str] = {}
        for line in dot.splitlines():
            edge = EDGE.match(line)
            if edge:
                source, target, label = edge.groups()
                if label is None:
                    self.start = target  # the unlabelled edge from the entry marker
                    continue
                for char in expand(label):
                    if (source, char) in self.table:
                        raise ValueError(f"not deterministic: {source} on {char!r}")
                    self.table[(source, char)] = target
                continue
            node = NODE.match(line)
            if node and "shape=doublecircle" in node.group(2):
                self.accepting.add(node.group(1))
        if self.start is None or not self.accepting:
            raise ValueError("no start edge or no accepting state in the DOT file")

    def accepts(self, text: str) -> bool:
        state = self.start
        for char in text:
            state = self.table.get((state, char))
            if state is None:
                return False
        return state in self.accepting


def main(argv: list[str]) -> int:
    dot_path = HERE / "c3l-parser.dot"
    if "--dot" in argv:
        dot_path = Path(argv[argv.index("--dot") + 1])
    automaton = Automaton(dot_path.read_text(encoding="utf-8"))
    states = {s for s, _ in automaton.table} | set(automaton.table.values())
    print(f"{len(states)} states, {len(automaton.table)} transitions, accepting {sorted(automaton.accepting)}")

    vectors = json.loads((ROOT / "vectors" / "c3l-vectors.json").read_text(encoding="utf-8"))
    bad = [c["input"] for c in vectors["parse"] if automaton.accepts(c["input"]) != ("error" not in c)]
    for item in bad:
        print(f"MISMATCH on vector {item!r}", file=sys.stderr)
    print(f"{len(vectors['parse'])} parse vectors, {len(bad)} mismatches")

    if "--exhaustive" in argv:
        sys.path.insert(0, str(ROOT / "src"))
        import c3l

        def reference(text: str) -> bool:
            try:
                c3l.parse(text)
            except c3l.C3LError:
                return False
            return True

        checked = 0
        for length in range(0, 6):
            for chars in itertools.product("0123456789/", repeat=length):
                text = "".join(chars)
                checked += 1
                if automaton.accepts(text) != reference(text):
                    bad.append(text)
                    print(f"MISMATCH on {text!r}", file=sys.stderr)
        for score in range(1, 351):
            text = f"{score}/350"
            checked += 1
            if not automaton.accepts(text):
                bad.append(text)
                print(f"MISMATCH on {text!r}", file=sys.stderr)
        print(f"{checked} generated strings compared with c3l.parse")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
