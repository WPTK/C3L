# C3L for Rust

A port of the C3L reference implementation (`src/c3l/__init__.py`) as the crate `c3l`, with no
dependencies. All arithmetic is exact, over integers and a small `Rational` type on `i128`;
"round" always means round half up and no floating point is used.

```rust
use c3l::*;

assert_eq!(serialize(267).unwrap(), "267/350");
assert_eq!(parse("267/350").unwrap(), 267);
assert_eq!(band(267).unwrap(), "Good");
assert_eq!(aggregate(&[100, 101]).unwrap(), 101);
assert_eq!(from_scale("3.5", "5").unwrap(), 245);
let r = to_scale(267, "5").unwrap();          // exact: 267/70
assert_eq!(r.to_string(), "267/70");
assert_eq!(r.to_fixed(2).unwrap(), "3.81");
```

## API

| Name | Meaning |
| --- | --- |
| `MIN_SCORE`, `MAX_SCORE`, `BAND_WIDTH`, `BANDS` | Constants. |
| `is_valid(score)`, `validate(score)` | An integer from 1 to 350. |
| `band(score)`, `band_range(name)` | Band name; lowest and highest score of a band. |
| `serialize(score)`, `parse(text)` | `"267/350"` and back; `parse` follows the spec's algorithm. |
| `aggregate(&scores)` | Mean of one or more scores, rounded half up. |
| `to_scale(score, max)`, `to_scale_rat` | Exact `Rational` on a scale with maximum `max` (a decimal string, or a `Rational`). |
| `from_scale(value, max)`, `from_scale_rat` | Score for a value on a scale: `max(1, round_half_up(350 * value / max))`, with `0 <= value <= max` and `max > 0`. |
| `half_stars`, `quarter_stars`, `ten_point`, `hundred_point` | Rounded variants (`Rational`, and an `i64` for the last). |
| `Rational` | `new`, `from_int`, `parse_decimal` (`"7.5"`, `"-0.01"`, `"1e-3"`), `times`, `divided_by`, `compare`, `round_half_up`, `to_fixed(places)`; `Display` is `"n/d"`. |
| `C3lError`, `Result` | Every failure is a `C3lError`. |

Rationals are `i128` pairs: an input that needs more than about 38 digits returns an error rather
than a wrong answer.

## Test

```
cd impl/rust
cargo test -- --nocapture
cargo clippy --all-targets -- -D warnings
cargo fmt --check
```

`tests/vectors.rs` replays every case (4041) from `tests/vectors.txt`, a flat form of
`vectors/c3l-vectors.json` made by `scripts/flatten_vectors.py`. To regenerate it, run
`python scripts/flatten_vectors.py`; `tests/test_impl_vectors.py` fails if it is out of date.
