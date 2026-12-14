"""Check the DNS TXT convention with dnspython (pip install dnspython)."""

import sys
from pathlib import Path

import dns.rdatatype
import dns.zone

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from abnf_mini import to_regex  # noqa: E402
from c3l_protocols import format_txt, parse_txt  # noqa: E402

failures = 0
zone = dns.zone.from_text((HERE / "example.zone").read_text(encoding="utf-8"), origin="example.org.")
expected = {"_c3l": 267, "_c3l.one": 1, "_c3l.top": 350, "_c3l.mid": 175}
seen = {}
for name, node in zone.nodes.items():
    for rdataset in node.rdatasets:
        if rdataset.rdtype == dns.rdatatype.TXT:
            for rdata in rdataset:
                strings = rdata.strings
                assert len(strings) == 1, strings
                seen[str(name)] = parse_txt(strings[0].decode("ascii"))[0]
if seen != expected:
    print(f"FAIL: zone gave {seen}, expected {expected}")
    failures += 1

regex = to_regex((HERE / "c3l-txt.abnf").read_text(encoding="utf-8"), "c3l-txt")
for n in range(1, 351):
    for with_band in (False, True):
        text = format_txt(n, with_band)
        if not regex.fullmatch(text) or parse_txt(text)[0] != n:
            print(f"FAIL: {text!r}")
            failures += 1
invalid = (HERE / "invalid.txt").read_text(encoding="utf-8").splitlines()
# These cannot live in the file, because editors strip the spaces or the line end.
invalid += ["v=C3L1; score=267/350 ", " v=C3L1; score=267/350", "v=C3L1; score=267/350\n"]
for text in invalid:
    try:
        parse_txt(text)
        print(f"FAIL: parser accepted {text!r}")
        failures += 1
    except c3l.C3LError:
        pass
    if regex.fullmatch(text) and "band=" not in text.split("; ")[-1]:
        print(f"FAIL: ABNF accepted {text!r}")
        failures += 1
print(f"dns-txt: zone {sorted(seen)}, {len(invalid)} invalid, {failures} failures")
sys.exit(1 if failures else 0)
