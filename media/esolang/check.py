"""Run the esolang programs for every score 1..350 and compare with c3l.band.

Usage: python media/esolang/check.py LANGUAGE [--stdlib-bf]

LANGUAGE is one of: brainfuck, shakespeare, intercal.
  brainfuck    runs `beef band.bf` (or, with --stdlib-bf, the small interpreter in bf.py)
  shakespeare  runs `shakespeare run band.spl` (pip install shakespearelang)
  intercal     compiles band.i with `ick` and runs the executable

Each run gets the score on stdin and must print the band name and a line feed.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

import c3l  # noqa: E402

DIGIT_WORDS = ("ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE")


def run_program(command: list[str], data: str) -> str:
    run = subprocess.run(command, input=data.encode("ascii"), capture_output=True, timeout=120)
    if run.returncode != 0:
        raise SystemExit(f"{command} failed on {data!r}: {run.stderr.decode(errors='replace')}")
    return run.stdout.decode("ascii")


def main(language: str, stdlib_bf: bool) -> int:
    if language == "brainfuck":
        if stdlib_bf:
            sys.path.insert(0, str(HERE))
            import bf

            code = (HERE / "band.bf").read_text(encoding="ascii")
            runner = lambda n: bf.run(code, f"{n}\n")  # noqa: E731
        else:
            runner = lambda n: run_program(["beef", str(HERE / "band.bf")], f"{n}\n")  # noqa: E731
    elif language == "shakespeare":
        runner = lambda n: run_program(["shakespeare", "run", str(HERE / "band.spl")], f"{n}\n")  # noqa: E731
    elif language == "intercal":
        tmp = tempfile.mkdtemp()
        source = Path(tmp) / "band.i"
        source.write_bytes((HERE / "band.i").read_bytes())
        # ick's generated C declares functions with empty parentheses, which C23
        # (the default of newer gcc) reads as "no arguments". Ask for C17; ick honours CC.
        env = {**os.environ, "CC": "gcc -std=gnu17"}
        build = subprocess.run(["ick", str(source)], capture_output=True, text=True, cwd=tmp, env=env)
        if build.returncode != 0:
            raise SystemExit(f"ick failed:\n{build.stdout}\n{build.stderr}")
        executable = str(Path(tmp) / "band")
        if not Path(executable).exists():
            raise SystemExit(
                f"ick produced no executable. stdout:\n{build.stdout}\nstderr:\n{build.stderr}\n"
                f"files: {sorted(p.name for p in Path(tmp).iterdir())}"
            )
        runner = lambda n: run_program(  # noqa: E731
            [executable], " ".join(DIGIT_WORDS[int(d)] for d in str(n)) + "\n"
        )
    else:
        raise SystemExit("language must be brainfuck, shakespeare or intercal")

    scores = list(range(c3l.MIN_SCORE, c3l.MAX_SCORE + 1))
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(runner, scores))
    problems = [
        f"{n}: got {got!r}, expected {c3l.band(n) + chr(10)!r}"
        for n, got in zip(scores, results)
        if got != c3l.band(n) + "\n"
    ]
    for item in problems:
        print(f"MISMATCH {item}", file=sys.stderr)
    print(f"{language}: {len(scores)} scores run, {len(problems)} mismatches")
    return 1 if problems else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    raise SystemExit(main(args[0] if args else "", "--stdlib-bf" in args))
