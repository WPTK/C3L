# Paper

`c3l.typ` is a short paper on the C3L scale, written in [Typst](https://typst.app/). Its Results section is
not typed: it reads `stats.json`, which `../scripts/ratings_stats.py` computes from a ratings CSV.

Build it (needs the Typst CLI; the PDF is not committed):

```sh
typst compile paper/c3l.typ paper/c3l.pdf
```

or, for this paper and the Ecmarkup spec together, `scripts/build_ecmarkup_typst.sh <output-dir>`. That script
also picks an installed sans-serif font and passes it as `--input font=NAME`; without the input the paper uses
the Libertinus Serif that is built into Typst.

## The data

`sample-ratings.csv` is an invented sample (invented titles, "Sample Author N" as author), and the committed
`stats.json` is generated from it with `--sample`. While `stats.json` says `"source": "sample"` the paper prints
"These figures come from an invented sample, not real ratings" on the first page and in the Data section.

To use a real export (columns `Title, Authors, Read Status, Dates Read, Star Rating, Review, C3L Rating`):

```sh
python scripts/ratings_stats.py path/to/ratings.csv --output paper/stats.json
```

Computed numbers in the static text are wrapped in `chk("EXPRESSION")[TEXT]`;
`tests/test_ecmarkup_typst_numbers.py` checks each against the Python reference implementation.
