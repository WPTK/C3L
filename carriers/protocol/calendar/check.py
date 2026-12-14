"""Parse the X-C3L-SCORE examples with icalendar and vobject (pip install icalendar vobject)."""

import sys
from pathlib import Path

import icalendar
import vobject

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402
from c3l_protocols import parse_ical_value  # noqa: E402

failures = 0


def expect(label, got, want):
    global failures
    if got != want:
        print(f"FAIL {label}: got {got!r}, want {want!r}")
        failures += 1


ics = (HERE / "example.ics").read_text(encoding="utf-8")
cal = icalendar.Calendar.from_ical(ics)
events = [c for c in cal.walk() if c.name == "VEVENT"]
expect("icalendar VEVENT count", len(events), 1)
expect("icalendar X-C3L-SCORE", str(events[0]["X-C3L-SCORE"]), "267/350")
expect("icalendar value parses", c3l.parse(str(events[0]["X-C3L-SCORE"])), 267)

vcf = (HERE / "example.vcf").read_text(encoding="utf-8")
card = vobject.readOne(vcf)
expect("vobject X-C3L-SCORE", card.contents["x-c3l-score"][0].value, "123/350")
expect("vobject value parses", c3l.parse(card.contents["x-c3l-score"][0].value), 123)

# The standalone parser agrees, and rejects a repeated or invalid property.
expect("standalone ics", parse_ical_value(ics), 267)
expect("standalone vcf", parse_ical_value(vcf), 123)
for bad in (ics.replace("X-C3L-SCORE:267/350", "X-C3L-SCORE:267/350\nX-C3L-SCORE:268/350"),
            ics.replace("267/350", "351/350"), ics.replace("X-C3L-SCORE:267/350\n", "")):
    try:
        parse_ical_value(bad)
        print("FAIL: standalone parser accepted a bad calendar")
        failures += 1
    except c3l.C3LError:
        pass
print(f"calendar: {failures} failures")
sys.exit(1 if failures else 0)
