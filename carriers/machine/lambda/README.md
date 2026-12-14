# Lambda calculus

`c3l.lambda` defines `validate` and `band` on Church numerals in the pure untyped lambda calculus. There are no
primitives: booleans, pairs, lists and arithmetic are all built from abstraction and application.

## Definitions

- `band n` is the band number 1 to 5 as a Church numeral, and the Church numeral 0 if `n` is 0 or over 350.
- `validate n` is the Church boolean `true` (`\t e. t`) for 1 to 350 and `false` otherwise.

How `band` works. `step` takes a pair (band so far, countdown list) and counts one more score: with an empty list it
starts the next band and a fresh list of 69 cells, otherwise it drops one cell. Starting from (0, empty) and applying
`step` n times gives band `ceil(n / 70)`, because the first score starts band 1 and each band holds 70 scores.
A Church numeral n applies a function n times, so `count n = fst (n step (pair 0 nil))`. The result is looked up by
applying `tail` that many times to a list `0 1 2 3 4 5`, so a count over 5 runs off the end and gives 0, as does a count of 0.
The numeral `n` is used once, and no subtraction or predecessor is needed, which keeps reduction short.

## Two ways to run it (`lam.py`)

- **Normal-order reduction.** `normal_form` reduces the leftmost outermost redex, also under lambdas, until none is
  left, and the result is compared term for term with the expected Church numeral or boolean. This is the
  definition running as lambda calculus, with no help from Python's arithmetic. One score takes between about
  20 and 4300 beta steps.
- **Closures.** `evaluate` translates the same term to Python closures, call by value. This is a translation, not a
  reduction, and relies on Python; it is a second, independent run of the same terms and is faster.

`check.py` runs both on every input from 0 to 400, for both definitions. That covers all 350 valid scores and 0 and
351 to 400 as the invalid ones. A full run takes about half a minute because of normal-order reduction. The unit tests
run the normal-order reducer on a subset (every band boundary and its neighbours) and the closures on all inputs.
