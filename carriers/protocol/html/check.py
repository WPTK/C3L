"""Extract the C3L markup of example.html with extruct (pip install extruct) and check the values."""

import sys
from pathlib import Path

import extruct
import lxml.html

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402

html = (HERE / "example.html").read_text(encoding="utf-8")
failures = 0


def expect(label, got, want):
    global failures
    if got != want:
        print(f"FAIL {label}: got {got!r}, want {want!r}")
        failures += 1


tree = lxml.html.fromstring(html)
expect("meta name", tree.xpath('//meta[@name="c3l-score"]/@content'), ["267/350"])
expect("meta name parses", c3l.parse(tree.xpath('//meta[@name="c3l-score"]/@content')[0]), 267)

data = extruct.extract(html, base_url="https://example.org/", syntaxes=["microdata", "rdfa"], uniform=True)

micro = [i for i in data["microdata"] if i.get("@type") == "Rating"]
expect("microdata count", len(micro), 1)
if micro:
    props = micro[0]
    expect("microdata ratingValue", str(props["ratingValue"]), "267")
    expect("microdata bestRating", str(props["bestRating"]), "350")
    expect("microdata worstRating", str(props["worstRating"]), "1")
    expect("microdata value valid", c3l.is_valid(int(props["ratingValue"])), True)

rdfa = data["rdfa"]
flat = {}
for node in rdfa:
    for key, values in node.items():
        if key.startswith("@"):
            continue
        flat.setdefault(key, []).extend(v.get("@value") if isinstance(v, dict) else v for v in values)
expect("rdfa ratingValue", flat.get("https://schema.org/ratingValue"), ["267"])
expect("rdfa bestRating", flat.get("https://schema.org/bestRating"), ["350"])
expect("rdfa worstRating", flat.get("https://schema.org/worstRating"), ["1"])
expect("rdfa c3l:score", flat.get("https://wptk.github.io/C3L/ns/score"), ["267/350"])
print(f"html: {failures} failures")
sys.exit(1 if failures else 0)
