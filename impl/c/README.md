# C3L for C

A C11 port of the C3L reference implementation (`src/c3l/__init__.py`): one header, `c3l.h`, and
one source file, `c3l.c`. Integer arithmetic only; "round" always means round half up. Values on
other scales are exact rationals (`c3l_rational`, an `int64_t` numerator and denominator in lowest
terms). An input whose exact value needs more than 64 bits returns `C3L_ERR_OVERFLOW` instead of
a wrong answer. Decimal inputs are strings such as `"7.5"`, `"-0.01"` or `"1e-3"`.

```c
#include "c3l.h"

char text[8];
c3l_serialize(267, text, sizeof text);          /* "267/350" */

int64_t score;
c3l_parse("267/350", &score);                   /* 267 */
c3l_from_scale("3.5", "5", &score);             /* 245 */

c3l_rational r;
char fixed[32];
c3l_to_scale(267, "5", &r);                     /* 267/70, exact */
c3l_rational_to_fixed(r, 2, fixed, sizeof fixed); /* "3.81" */
```

## API

Every function that can fail returns a `c3l_status` (`C3L_OK` is 0); `c3l_strerror` describes it.

| Function | Meaning |
| --- | --- |
| `c3l_is_valid`, `c3l_validate` | An integer from 1 to 350. |
| `c3l_band`, `c3l_band_range` | Band name; lowest and highest score of a band. |
| `c3l_serialize`, `c3l_parse` | `"267/350"` and back; `c3l_parse` follows the spec's algorithm. |
| `c3l_aggregate` | Mean of `n >= 1` scores, rounded half up. |
| `c3l_to_scale`, `c3l_to_scale_rat` | Exact rational on a scale with maximum `max`. |
| `c3l_from_scale`, `c3l_from_scale_rat` | Score for a value on a scale: `max(1, round_half_up(350 * value / max))`, with `0 <= value <= max` and `max > 0`. |
| `c3l_half_stars`, `c3l_quarter_stars`, `c3l_ten_point`, `c3l_hundred_point` | Rounded variants. |
| `c3l_rational_make`, `_parse`, `_mul`, `_div`, `_compare`, `_round_half_up`, `_to_fixed`, `_to_string` | Rational helpers; `_to_fixed` rounds half up. |

## Test

```
cd impl/c
make test CC=gcc      # or CC=clang
```

which is the same as

```
cc -std=c11 -Wall -Wextra -Werror -pedantic -o build/run_vectors c3l.c tests/run_vectors.c
./build/run_vectors tests/vectors.txt
```

C has no JSON reader in its standard library, so `tests/run_vectors.c` replays
`tests/vectors.txt`, a flat form of `vectors/c3l-vectors.json` (4041 cases) made by
`scripts/flatten_vectors.py`. Regenerate it with `python scripts/flatten_vectors.py`;
`tests/test_impl_vectors.py` fails if it is out of date. A vector whose input is not an integer
(a string, `null`, `267.5`) cannot be passed to the typed API, so the runner only checks that the
vector expects a rejection.
