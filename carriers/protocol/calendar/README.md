# Calendar and contact records

Nothing here is registered with IANA or anyone else. `X-` property names are private extensions by RFC 5545
section 3.8.8.2 and RFC 6350 section 6.10; this convention does not ask for registration.

## Rule

- iCalendar (RFC 5545): the property `X-C3L-SCORE` on a `VEVENT`, once, with a text value that is a C3L string `N/350`.
- vCard (RFC 6350): the property `X-C3L-SCORE` on a `VCARD`, once, with the same value form.
- The value is the C3L string rules: no spaces, no leading zero, 1 to 350, denominator exactly 350. No parameters are defined.
- A reader ignores the property if it is repeated or invalid.

`example.ics` and `example.vcf` carry one score each. The timestamps in `example.ics` are the Unix epoch and mean
nothing. `check.py` parses `example.ics` with `icalendar` and `example.vcf` with `vobject`, reads the property and
checks the value with the C3L string rules. It also runs the standalone `parse_ical_value`
(`../c3l_protocols.py`), which unfolds lines first, on the same text and on three bad variants (repeated property, 351, missing property).
