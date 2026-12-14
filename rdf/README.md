# rdf

C3L as linked data: a vocabulary, a SKOS concept scheme of the bands, SHACL shapes, a JSON-LD context, examples and SPARQL queries.

The namespace is `https://wptk.github.io/C3L/ns#`, written `c3l:` below. It is a name for the terms. It is not a page you can fetch. The Schema.org version of a rating is in `../jsonld/`.

The rules are those of the specification in `../spec/c3l.bs`:

- A score is an integer from 1 to 350.
- A score is written as `N/350`, for example `267/350`. `N` has no leading zero.
- The bands are Poor 1 to 70, Fair 71 to 140, Average 141 to 210, Good 211 to 280 and Excellent 281 to 350.
- An aggregate is the mean of the scores, rounded half up to a whole score.

## Files

| File | What it is |
| --- | --- |
| `c3l.ttl` | The vocabulary in RDFS and OWL 2, in Turtle. This is the source. |
| `c3l.rdf` | The same vocabulary as RDF/XML. Generated. |
| `c3l.nt` | The same vocabulary as N-Triples. Generated. |
| `bands.skos.ttl` | The five bands as a SKOS concept scheme with an ordered collection. |
| `shapes.ttl` | SHACL shapes for a rating. |
| `context.jsonld` | A JSON-LD 1.1 context with short terms for the vocabulary. |
| `examples/` | Valid and invalid ratings, each in Turtle and in JSON-LD. |
| `queries/band-of-rating.rq` | The band of each rating, computed from the score. |
| `queries/aggregate.rq` | The aggregate of all ratings in a graph. |
| `queries/band-mismatch.rq` | Ratings whose stated band is not the band of their score. |

`c3l.rdf` and `c3l.nt` are written by `python scripts/build_rdf.py` from `c3l.ttl`. Do not edit them by hand.

## Vocabulary

| Term | Kind | Meaning |
| --- | --- | --- |
| `c3l:Rating` | class | A rating. Subclass of `schema:Rating`, with `schema:bestRating` 350 and `schema:worstRating` 1, and exactly one `c3l:score`. |
| `c3l:Band` | class | One of the five bands. |
| `c3l:score` | property | The score. Range `c3l:ScoreValue`, which is `xsd:integer` restricted to 1 to 350. Subproperty of `schema:ratingValue`. |
| `c3l:serialization` | property | The score as `N/350`. |
| `c3l:band` | property | The band of the score. |
| `c3l:lowestScore`, `c3l:highestScore` | properties | The inclusive range of a band. |
| `c3l:Poor`, `c3l:Fair`, `c3l:Average`, `c3l:Good`, `c3l:Excellent` | individuals | The bands. Also the concepts of the SKOS scheme `c3l:BandScheme`. |

Short terms in `context.jsonld`: `id`, `type`, `Rating`, `Band`, `score`, `serialization`, `band`, `lowestScore`, `highestScore`, and the five band names. The value of `band` is read as a band IRI, so `"band": "Good"` means `c3l:Good`.

## What each language enforces

- OWL 2 (`c3l.ttl`): the score range is a datatype restriction (`owl:withRestrictions` with `xsd:minInclusive` 1 and `xsd:maxInclusive` 350) used as the range of `c3l:score`, `c3l:lowestScore` and `c3l:highestScore`. A rating has exactly one score, and `c3l:score`, `c3l:serialization` and `c3l:band` each have at most one value. The five bands are the only members of `c3l:Band`. A rating is a `schema:Rating`, and its score is also its `schema:ratingValue`. OWL has an open world and no way to compare a string with a number, so it does not say that a band or a serialization agrees with the score.
- SHACL (`shapes.ttl`): exactly one score, an `xsd:integer` from 1 to 350. A serialization matches `^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$`. A band is one `c3l:Band` and agrees with every score of the rating. A serialization in the right form agrees with the score (a SHACL-SPARQL constraint).

## Examples

Each example is a `.ttl` file and a `.jsonld` file with the same graph. A valid example conforms to `shapes.ttl`. An invalid example breaks exactly one rule, and the table names the shape and the constraint component that report it.

| Example | Result | Shape | Constraint component | What it shows |
| --- | --- | --- | --- | --- |
| `valid-rating` | valid | | | Score 267 with serialization and band Good |
| `valid-score-only` | valid | | | A score and nothing else |
| `valid-boundaries` | valid | | | The first and last score of every band |
| `valid-ratings-aggregate` | valid | | | Scores 267, 300 and 250, aggregate 272 |
| `valid-ratings-half` | valid | | | Scores 100 and 101, aggregate 101 (the mean 100.5 rounds up) |
| `invalid-score-zero` | invalid | `c3ls:ScoreShape` | `sh:MinInclusiveConstraintComponent` | Score 0 is below 1 |
| `invalid-score-351` | invalid | `c3ls:ScoreShape` | `sh:MaxInclusiveConstraintComponent` | Score 351 is above 350 |
| `invalid-score-decimal` | invalid | `c3ls:ScoreShape` | `sh:DatatypeConstraintComponent` | Score 267.5 is not an integer |
| `invalid-score-missing` | invalid | `c3ls:ScoreShape` | `sh:MinCountConstraintComponent` | A rating with no score |
| `invalid-score-two` | invalid | `c3ls:ScoreShape` | `sh:MaxCountConstraintComponent` | A rating with two scores |
| `invalid-serialization-leading-zero` | invalid | `c3ls:SerializationShape` | `sh:PatternConstraintComponent` | `07/350` has a leading zero |
| `invalid-serialization-denominator` | invalid | `c3ls:SerializationShape` | `sh:PatternConstraintComponent` | `267/100` has the wrong denominator |
| `invalid-serialization-mismatch` | invalid | `c3ls:SerializationAgreesWithScoreShape` | `sh:SPARQLConstraintComponent` | Score 267 with serialization `266/350` |
| `invalid-band-mismatch` | invalid | `c3ls:BandAgreesWithScoreShape` | `sh:OrConstraintComponent` | Score 267 with band Excellent |

In the shape names, `c3ls:` is `https://wptk.github.io/C3L/shapes#`.

## Queries

All three queries are SPARQL 1.1 and use whole-number arithmetic only.

- `band-of-rating.rq` finds the band whose lowest score is `70 * FLOOR((score - 1) / 70) + 1`. It needs the bands from `c3l.ttl` in the same graph.
- `aggregate.rq` returns `FLOOR((2 * SUM(?s) + COUNT(?s)) / (2 * COUNT(?s)))`, which is the mean rounded half up. It matches `c3l.aggregate` and does not use floating-point rounding. Run it over one set of ratings at a time.
- `band-mismatch.rq` lists the ratings whose `c3l:band` differs from the band computed from the score. It needs `c3l.ttl` in the same graph.

## Checking

```
pip install rdflib pyshacl
python scripts/check_rdf.py
```

`scripts/check_rdf.py` parses every file here, compares the vocabulary and the shapes with the reference implementation `c3l`, validates every example with SHACL and compares the result with the table above, runs the queries over the examples and over all 350 scores and compares them with `c3l`, and checks that `c3l.rdf` and `c3l.nt` are isomorphic to `c3l.ttl`. It exits with a non-zero status on any failure.

`tests/test_rdf.py` needs only pytest. It checks with regular expressions that the numbers in these files equal `c3l`, that the serialization pattern accepts exactly the 350 valid strings, and that every file in `examples/` is in the table above. When rdflib and pyshacl are installed it also runs `scripts/check_rdf.py`.
