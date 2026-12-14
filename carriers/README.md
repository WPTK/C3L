# Carriers

Ways to carry a C3L score (an integer 1 to 350, written `N/350`, in bands of 70) inside existing protocols and file
formats, by chance and paper procedures, and on abstract machines. Each item has its own folder with a README that
states the rule, and a check that CI runs: `scripts/check_carriers.sh OUT_DIR [protocol|procedure|machine|all]`
runs them and leaves viewable outputs in `OUT_DIR/carriers/`. The workflow is `.github/workflows/carriers.yml`.
`tests/test_carriers.py` runs every pure-Python part with only pytest installed.

Nothing here is registered with IANA, W3C, Adobe, or any other body. Where a registration template appears it says so.

## protocol/

| Item | Folder | Checked with |
| --- | --- | --- |
| HTTP header field `C3L-Score` (RFC 8941 Structured Field) | `protocol/http-header` | `http-sfv` |
| Media type `application/c3l+json`, file extension `.c3l` | `protocol/media-type` | `jsonschema` |
| URI scheme `c3l:` | `protocol/uri-scheme` | the parse vectors, an ABNF translator |
| DNS TXT record `_c3l` | `protocol/dns-txt` | `dnspython` |
| HTML meta, Open Graph style, microdata, RDFa | `protocol/html` | `extruct`, `lxml` |
| Atom and RSS element `c3l:score` | `protocol/feed` | `xmllint`, `jing` |
| XMP `c3l:Score`, `c3l:Band` and `xmp:Rating` | `protocol/xmp` | `exiftool` on a PNG and a PDF |
| ID3v2 `TXXX:C3L` and Vorbis comment `C3L` | `protocol/audio` | `mutagen` |
| iCalendar and vCard `X-C3L-SCORE` | `protocol/calendar` | `icalendar`, `vobject` |
| Git trailer and notes | `protocol/git` | `git interpret-trailers` |

`protocol/c3l_protocols.py` holds the standalone parsers. `protocol/abnf_mini.py` turns the small ABNF files into regular expressions.

## procedure/

| Item | Folder | Checked with |
| --- | --- | --- |
| Dice: d10, d7 and d5; or four d6 with rejection | `procedure/dice` | exact enumeration of every outcome |
| Playing cards | `procedure/cards` | exact enumeration of every outcome |
| Paper slide rule, linear and circular | `procedure/slide-rule` | SVG tick coordinates against the exact conversion |
| Lookup wheel (volvelle) | `procedure/volvelle` | SVG geometry |

## machine/

| Item | Folder | Checked with |
| --- | --- | --- |
| Turing machine | `machine/turing` | simulator, all scores 1 to 350 and rejects |
| Lambda calculus | `machine/lambda` | normal-order reducer and Python closures, 0 to 400 |
| Counter machine | `machine/counter` | simulator, 0 to 1000 |
| Scratch 3 project | `machine/scratch` | `scratch-vm` under Node |

A cellular automaton or tag system was not added: it would not have been small and fully checked.
