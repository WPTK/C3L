# C3L in HTML

Nothing here is registered with any registry. `c3l-score` and the `c3l` prefix are proposals.

## Rule

A page states the score of the thing it describes in any of four ways. All carry the same value; a page that uses
more than one uses the same score in each.

| Form | Markup | Value |
| --- | --- | --- |
| Meta name | `<meta name="c3l-score" content="267/350">` | the C3L string `N/350` |
| Open Graph style property | `<meta property="c3l:score" content="267/350">` with `prefix="c3l: https://wptk.github.io/C3L/ns/"` on `html` | the C3L string `N/350` |
| Microdata | `itemscope itemtype="https://schema.org/Rating"` with `ratingValue`, `bestRating`, `worstRating` | `267`, `350`, `1` |
| RDFa | `vocab="https://schema.org/" typeof="Rating"` with the same three properties | `267`, `350`, `1` |

- The meta forms hold the full string and are parsed with the C3L string rules (no spaces, no leading zero).
- The Schema.org forms hold the numerator in `ratingValue`, with `bestRating` exactly `350` and `worstRating` exactly `1`.
  This is the same mapping as `jsonld/` in this repository.
- The meta name form is for generators and crawlers that read `name`/`content` pairs; the property form is for
  processors that read RDFa prefixes, as the Open Graph protocol does.

`example.html` uses all four. `check.py` extracts them with `extruct` (microdata and RDFa) and `lxml` (meta name) and
checks every value, including that the score is a valid C3L score.
