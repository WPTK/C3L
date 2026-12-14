# URI scheme c3l:

Nothing here is registered with IANA or anyone else. The template is written in the form of RFC 7595 section 7.4
so it can be submitted if WPTK chooses to; until then the scheme name is only a proposal.

## Rule

A C3L URI is the scheme, a colon and the score numerator in decimal. The denominator 350 is implied and never written:

```
c3l:267
```

The ABNF is in [`c3l-uri.abnf`](c3l-uri.abnf). The scheme name is case-insensitive as in RFC 3986 (`C3L:267` is the
same URI); the canonical form is lower case. The numerator follows the rules of the C3L string parser: ASCII digits
only, no leading zero, 1 to 350. There is no authority, path, query or fragment: `c3l:267?x`, `c3l:267#x`, `c3l:267/350`,
`c3l://267` and `c3l:0267` are all errors. A C3L URI identifies a value, not a resource; it is never dereferenced.

`parse_uri` in `../c3l_protocols.py` implements the rule. It is replayed against every `parse` case of
`vectors/c3l-vectors.json` (a vector `N/350` becomes `c3l:N`) and must give the same score or the same rejection.

## Registration template (not registered)

```
Scheme name: c3l
Status: provisional (proposed; not registered)
Applications/protocols that use this scheme name: software that records or
  exchanges a C3L rating score as a value
Contact: WPTK, https://github.com/WPTK/C3L
Change controller: WPTK
References: https://github.com/WPTK/C3L (spec/c3l.bs, this folder)
Scheme syntax: see c3l-uri.abnf
Scheme semantics: the URI denotes the C3L score N out of 350
Encoding considerations: ASCII digits only
Interoperability considerations: none known
Security considerations: the URI carries no host, path or query and is never
  dereferenced; a parser rejects anything but the exact form
```

## Check

`check.py` parses `c3l-uri.abnf` examples with the standalone parser and, for the grammar, converts the ABNF
into a regular expression through a small translator and compares both on every string from `c3l:0` to `c3l:400`
and on the invalid examples.
