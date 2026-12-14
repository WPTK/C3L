# C3L

[![CI](https://github.com/WPTK/C3L/actions/workflows/ci.yml/badge.svg)](https://github.com/WPTK/C3L/actions/workflows/ci.yml)

C3L is a rating scale with 350 points. The name is short for CCCL, which is 350 in Roman numerals.
It is also called the 350-star rating system.

## Documents

| Document | What it is | Where |
| -------- | ---------- | ----- |
| Index | Links to every version of C3L | [wptk.github.io/C3L](https://wptk.github.io/C3L/) · [source](site/index.html) |
| C3L specification (Bikeshed) | The normative spec: scores, bands, serialization, aggregation, conversion | [Published](https://wptk.github.io/C3L/spec/) · [source](spec/c3l.bs) |
| The 350-Star Rating System | The original proposal, and the source of truth for the scale | [wptk.org/350.html](https://wptk.org/350.html) |
| Reference implementation | Python, no dependencies | [src/c3l/\_\_init\_\_.py](src/c3l/__init__.py) |
| Test suite | Every example from the proposal and every number in the spec | [tests/](tests/) |

Each later phase in the [roadmap](#roadmap) adds a document. It gets a row here when it lands.

This repo holds the spec (written in [Bikeshed](https://speced.github.io/bikeshed/)), a reference
implementation in Python with no dependencies, and tests that check every number in the spec against
the implementation.

## The scale

A C3L score is a whole number from 1 to 350. 0 is not a score, and scores never have decimals.
A score is written as `267/350`.

| Band      | Scores     | In short                                         |
| --------- | ---------- | ------------------------------------------------ |
| Poor      | 1 to 70    | Significant flaws; made you question life choices |
| Fair      | 71 to 140  | Below average, yet still weirdly charming        |
| Average   | 141 to 210 | The oatmeal of ratings: filling but forgettable  |
| Good      | 211 to 280 | Genuinely enjoyable; would probably recommend    |
| Excellent | 281 to 350 | Made you feel like you discovered gravity        |

"Round" always means round half up: 262.5 becomes 263. An average of several scores is rounded to
a whole score the same way.

## Worked example: 267

267 is in the Good band and is written `267/350`.

| Scale                          | Formula       | 267 is |
| ------------------------------ | ------------- | ------ |
| 5-star                         | W ÷ 70        | 3.81   |
| 10-point                       | W ÷ 35        | 7.63   |
| 100-point                      | W ÷ 3.5       | 76.29  |
| Percentage                     | W ÷ 3.5       | 76.29% |
| 4.0 scale                      | W ÷ 87.5      | 3.05   |
| 3-star                         | 3 × W ÷ 350   | 2.29   |
| 5-star, half-stars             | rounded to 0.5 | 4.0   |
| 5-star, quarter-stars          | rounded to 0.25, kept between 0.25 and 5.00 | 3.75 |
| 10-point, one decimal          | rounded to 0.1 | 7.6   |
| 100-point, integer             | rounded to 1  | 76     |

Going the other way, a value S on a scale with maximum M becomes W = 350 × (S ÷ M), rounded half
up, and never less than 1. So 7.5 out of 10 is 262.5, which becomes 263.

## Using the reference implementation

```python
import c3l

c3l.validate(267)          # 267 (raises c3l.C3LError for 0, 351, 267.5, ...)
c3l.band(267)              # 'Good'
c3l.serialize(267)         # '267/350'
c3l.parse("267/350")       # 267
c3l.aggregate([267, 280])  # 274 (the mean is 273.5)
c3l.to_scale(267, 5)       # Fraction(267, 70), exact
c3l.to_fixed(c3l.to_scale(267, 5), 2)  # '3.81'
c3l.from_scale("7.5", 10)  # 263
c3l.half_stars(267)        # Fraction(4, 1)
c3l.quarter_stars(267)     # Fraction(15, 4), which is 3.75
c3l.ten_point(267)         # Fraction(38, 5), which is 7.6
c3l.hundred_point(267)     # 76
```

Results that can have decimals come back as exact `Fraction` values. Use `to_fixed(value, places)`
to print them.

## Building locally

Tests (Python 3.11 or later):

```sh
pip install pytest
python -m pytest
```

Spec:

```sh
pip install bikeshed
bikeshed update
mkdir -p _site/spec && cp -r site/. _site/
bikeshed --die-on=warning spec spec/c3l.bs _site/spec/index.html
```

That writes the whole site to `_site/`: the index page from `site/` at the root and the spec under
`spec/`. Serve `_site/` over HTTP to see it with its fonts and styles. On Windows, set
`PYTHONUTF8=1` first.

Every computed number in `spec/c3l.bs` is wrapped in `<span data-check="...">`, and
`tests/test_spec_numbers.py` evaluates each one against the implementation. If you change a number
in the spec, change or add its check.

CI runs the tests, builds the spec and publishes it to GitHub Pages on every push to `main`.
Workflow actions are pinned in `.github/workflows/actions.lock`; after editing a workflow, run
`gh actions-lock` (from the [gh-actions-lock](https://github.com/github/gh-actions-lock) extension).

## Roadmap

Phase 1 (this repo as it stands): spec, reference implementation, tests and CI.

- **Phase 2:** a WebIDL `C3LScore` interface in the spec, and an ABNF grammar for the serialization.
- **Phase 3:** a JSON Schema for a C3L record, plus a script that validates a `ratings.csv` export
  (columns: Title, Authors, Read Status, Dates Read, Star Rating, Review, C3L Rating). It will flag
  invalid scores, bad formatting, and star ratings that disagree with the C3L score.
- **Phase 4:** the spec as an Internet-Draft in kramdown-rfc or xml2rfc, in the April Fools RFC
  tradition.
- **Phase 5:** Schema.org JSON-LD for ratings on wptk.org (`bestRating` 350, `worstRating` 1).
- **Phase 6:** an Alloy model checking that quarter-star round trips stay in the same band, and a
  SQL table with CHECK constraints and a band column.
- **Phase 7:** a Typst paper with real statistics from real ratings.

## License

[MIT](LICENSE)
