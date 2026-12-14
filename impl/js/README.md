# C3L for JavaScript

An exact, dependency-free port of the C3L reference implementation (`src/c3l/__init__.py`).
One ES module, `c3l.js`, runs unchanged in browsers and Node 18 or later. Declarations are in
`c3l.d.ts`. All arithmetic uses integers and BigInt rationals; nothing is computed with binary
floating point, and "round" always means round half up.

```js
import * as c3l from "./c3l.js";

c3l.serialize(267);              // "267/350"
c3l.parse("267/350");            // 267
c3l.band(267);                   // "Good"
c3l.aggregate([100, 101]);       // 101
c3l.fromScale("3.5", "5");       // 245  (350 * 3.5 / 5)
c3l.toScale(267, 5).toString();  // "267/70", exact
c3l.toScale(267, 5).toFixed(2);  // "3.81"
c3l.quarterStars(267).toFixed(2) // "3.75"
```

## API

| Name | Meaning |
| --- | --- |
| `MIN_SCORE`, `MAX_SCORE`, `BAND_WIDTH`, `BANDS` | Constants (1, 350, 70, five band names). |
| `isValid(x)`, `validate(x)` | `true` for an integer 1 to 350 (Number or BigInt); `validate` returns it or throws `C3LError`. |
| `band(score)`, `bandRange(name)` | Band name of a score; lowest and highest score of a band. |
| `serialize(score)`, `parse(text)` | `"267/350"` and back. `parse` follows the spec's algorithm and throws `C3LError` on anything else. |
| `aggregate(scores)` | Mean of one or more scores, rounded half up. |
| `toScale(score, max)` | Exact `Rational` on a scale with maximum `max`. |
| `fromScale(value, max)` | Score for a value on a scale: `max(1, roundHalfUp(350 * value / max))`, with `0 <= value <= max` and `max > 0`. |
| `halfStars`, `quarterStars`, `tenPoint`, `hundredPoint` | Rounded variants. The first three return a `Rational`, the last a Number. |
| `roundHalfUp(x)`, `toFixed(x, places)` | Round half up to an integer; fixed-decimal string, half up. |
| `Rational` | Exact fraction with BigInt `num` and `den` (lowest terms, `den > 0`), `plus`, `times`, `dividedBy`, `compare`, `equals`, `roundHalfUp`, `toFixed`, `toString` (`"n/d"`). |

Numbers on other scales are accepted as decimal strings (`"7.5"`, `"1e-3"`), BigInts, `Rational`
values or Numbers. Pass strings when the value matters: a Number is read through its shortest
decimal form (`0.1` means 1/10), so it is never worse than the float you typed, but a string
cannot lose anything. Errors are `C3LError` instances.

## Test

```
cd impl/js
node --test
```

`test/vectors.test.js` replays every case in `vectors/c3l-vectors.json` (4041 cases).
