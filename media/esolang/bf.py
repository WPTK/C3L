"""A small Brainfuck interpreter used by the tests, with 8-bit wrapping cells.

It stands in for beef when beef is not installed. CI runs the real beef as well.
"""

from __future__ import annotations


def run(code: str, data: str, limit: int = 50_000_000) -> str:
    program = [c for c in code if c in "+-<>[],."]
    jumps: dict[int, int] = {}
    stack: list[int] = []
    for i, c in enumerate(program):
        if c == "[":
            stack.append(i)
        elif c == "]":
            j = stack.pop()
            jumps[i], jumps[j] = j, i
    tape = [0] * 30000
    ptr = pc = steps = 0
    reader = iter(data.encode("latin-1"))
    out = bytearray()
    while pc < len(program):
        c = program[pc]
        if c == "+":
            tape[ptr] = (tape[ptr] + 1) & 255
        elif c == "-":
            tape[ptr] = (tape[ptr] - 1) & 255
        elif c == ">":
            ptr += 1
        elif c == "<":
            ptr -= 1
        elif c == ".":
            out.append(tape[ptr])
        elif c == ",":
            tape[ptr] = next(reader, 0)
        elif c == "[":
            if tape[ptr] == 0:
                pc = jumps[pc]
        elif c == "]":
            if tape[ptr] != 0:
                pc = jumps[pc]
        pc += 1
        steps += 1
        if steps > limit:
            raise RuntimeError("step limit exceeded")
    return out.decode("latin-1")
