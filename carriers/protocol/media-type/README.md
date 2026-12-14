# Media type application/c3l+json and the .c3l file

Nothing here is registered with IANA or anyone else. The template below is written in the form of RFC 6838
section 5.6 so that it can be submitted if WPTK chooses to; until then the name is only a proposal.

## Rule

A C3L record file is a UTF-8 JSON text (RFC 8259) that is valid against
[`schema/c3l-record.schema.json`](../../../schema/c3l-record.schema.json): an object with `title` and `score`
(an integer from 1 to 350), and optionally `serialized` (`N/350`), `band`, `authors`, `dates` and `review`.
`serialized` and `band`, when present, agree with `score`. The file extension is `.c3l`.

`example.c3l` is a valid record. `invalid/` holds records that must be rejected.

## Registration template (not registered)

```
Type name: application
Subtype name: c3l+json
Required parameters: N/A
Optional parameters: N/A
Encoding considerations: binary (UTF-8 JSON text)
Security considerations: The content is data only and carries no active
  content. A receiver validates it against the schema before use and does not
  trust the title or review text. See the security considerations of RFC 8259.
Interoperability considerations: The structured syntax suffix +json means
  generic JSON processors can read it. The schema is at
  https://wptk.github.io/C3L/schema/c3l-record.schema.json
Published specification: https://github.com/WPTK/C3L (schema/c3l-record.schema.json)
Applications that use this media type: programs that exchange C3L ratings
Fragment identifier considerations: as for application/json (RFC 6901 JSON
  Pointer is recommended)
Additional information:
  Deprecated alias names for this type: N/A
  Magic number(s): N/A
  File extension(s): .c3l
  Macintosh file type code(s): N/A
Person & email address to contact for further information: WPTK,
  https://github.com/WPTK/C3L
Intended usage: COMMON
Restrictions on usage: none
Author: WPTK
Change controller: WPTK
Provisional registration? N/A (not registered)
```

## Check

`check.py` validates `example.c3l` with the `jsonschema` library, confirms every file in `invalid/` is rejected by the
schema or by the cross-field rule, and compares the verdict with the standalone `check_record` in
`../c3l_protocols.py`.
