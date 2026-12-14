# C3L as Gherkin features

The conformance requirements of the C3L specification as executable scenarios:

| Feature                    | Covers |
| -------------------------- | ------ |
| `bands.feature`            | what a score is, the five bands, the bands at their boundaries |
| `serialization.feature`    | writing a score, parsing accepted and rejected strings, the ABNF grammar |
| `aggregation.feature`      | the mean, ties on a half going up, empty and invalid lists |
| `conversion.feature`       | converting to and from other scales (7.5 out of 10 is 263), rounding halves up |
| `rounded_variants.feature` | the four displays, the quarter-star clamp for scores 1 to 8, the quarter-star round trip that lowers the band for 32 scores |

The step definitions are in `steps/c3l_steps.py`. Each step runs against the reference
implementation in `src/c3l`; `environment.py` puts `src/` on the path, so nothing needs to be
installed except `behave`. `behave` is not a dependency of the main test suite.
`tests/test_docs_more_numbers.py` also recomputes every row of every Examples table without
`behave`, so a wrong number fails `python -m pytest` too.

## Run

    python -m pip install behave
    python -m behave docs/gherkin

`scripts/build_docs_more.sh OUT_DIR` runs the features as its last step. Gherkin has no rendered
form, so nothing is written to `OUT_DIR` for it.