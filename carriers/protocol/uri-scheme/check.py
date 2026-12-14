"""Compare the c3l: URI ABNF (translated to a regex), the standalone parser and the examples."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from abnf_mini import to_regex  # noqa: E402
from c3l_protocols import parse_uri  # noqa: E402

regex = to_regex((HERE / "c3l-uri.abnf").read_text(encoding="utf-8"), "c3l-uri")
failures = 0
candidates = [f"c3l:{n}" for n in range(0, 1001)]
candidates += ["C3L:267", "c3l:", "c3l:0267", "c3l:+7", "c3l:267/350", "c3l:267?x=1", "c3l:267#x", "c3l://267",
               "c3l:267 ", " c3l:267", "c3l:\uff12", "c3l:0", "http:267", "c3l:3.5"]
for text in candidates:
    try:
        parse_uri(text)
        parsed = True
    except c3l.C3LError:
        parsed = False
    if parsed != bool(regex.fullmatch(text)):
        print(f"FAIL: {text!r}: parser {parsed}, ABNF {not parsed}")
        failures += 1
accepted = sum(1 for t in candidates if regex.fullmatch(t))
if accepted != 351:  # c3l:1..c3l:350 plus C3L:267
    print(f"FAIL: ABNF accepted {accepted} candidates, expected 351")
    failures += 1
print(f"uri-scheme: {len(candidates)} candidates, {failures} failures")
sys.exit(1 if failures else 0)
