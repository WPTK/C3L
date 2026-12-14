# jsonld

Schema.org JSON-LD for C3L ratings.

- `review.json` is a `Review` whose `reviewRating` is a `Rating` with `ratingValue` 267, `bestRating` 350 and `worstRating` 1.
- `aggregate-rating.json` is a `Book` with an `AggregateRating`. Its `ratingValue` is `c3l.aggregate([267, 300, 250])`, which is 272: the mean 272.33 rounded half up to a whole score. `ratingCount` is the number of scores aggregated.

## Rules

- `ratingValue` is a whole number from 1 to 350, never a decimal, never a string.
- `bestRating` is always 350 and `worstRating` is always 1.
- An aggregate is computed with `c3l.aggregate`, not by averaging with floating-point numbers.
- The `Rating` carries the number only. The serialized form `267/350` and the band name are not Schema.org properties and are not included.

## Generating

`scripts/c3l_jsonld.py` builds these objects. The committed files are its output:

```
PYTHONPATH=src python scripts/c3l_jsonld.py review 267 --title "Example Book One" --author "Example Reviewer" --body "Invented example review."
PYTHONPATH=src python scripts/c3l_jsonld.py aggregate 267 300 250 --title "Example Book One"
```

`tests/test_jsonld.py` checks that the committed files equal that output and that every rating number is a valid score.
