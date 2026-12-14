# DNS TXT record convention

Nothing here is registered with IANA or anyone else. The label `_c3l` and the version tag `C3L1` are only a proposal.

## Rule

A domain publishes one C3L score for the name by a TXT record at the label `_c3l` under that name:

```
_c3l.example.org. 3600 IN TXT "v=C3L1; score=267/350"
```

The record has one character-string whose text matches [`c3l-txt.abnf`](c3l-txt.abnf):

- `v=C3L1` first, then `; ` (semicolon and one space), then `score=` and a C3L string (`N/350`, parsed by the
  C3L string rules: no leading zero, 1 to 350, denominator exactly 350).
- Optionally `; band=` and the band name, which must be the band of the score, with the capitalisation of the table.
- Matching is case-sensitive. No other tag, no extra space and no trailing text is allowed.
- A resolver that finds more than one valid record at the name, or any invalid record, uses none of them. A TXT
  record at `_c3l` that does not start with `v=C3L1` is ignored.
- A record whose text is longer than one character-string (255 octets) is never valid; a valid record is far shorter.

`example.zone` is a zone file with valid records, and `invalid.txt` lists texts that must be rejected.
`check.py` loads the zone with `dnspython`, reads each TXT string back and parses it with `parse_txt` in
`../c3l_protocols.py`. The ABNF cannot say that the band matches the score; the parser checks that. It also compares the ABNF (translated to a regex) with the parser on all 350 scores.
