# C3L for Go

A port of the C3L reference implementation (`src/c3l/__init__.py`) as package `c3l`. Standard
library only (`math/big` for exact rationals). "Round" always means round half up, done with
integers; no floating point is used.

```go
import c3l "github.com/WPTK/C3L/impl/go"

s, _ := c3l.Serialize(267)          // "267/350"
n, _ := c3l.Parse("267/350")        // 267
b, _ := c3l.Band(267)               // "Good"
m, _ := c3l.Aggregate([]int{100, 101}) // 101
w, _ := c3l.FromScale("3.5", "5")   // 245
r, _ := c3l.ToScale(267, "5")       // *big.Rat 267/70, exact
f, _ := c3l.ToFixed(r, 2)           // "3.81"
```

## API

| Name | Meaning |
| --- | --- |
| `MinScore`, `MaxScore`, `BandWidth`, `Bands` | Constants. |
| `IsValid(score)`, `Validate(score)` | An integer from 1 to 350. |
| `Band(score)`, `BandRange(name)` | Band name; lowest and highest score of a band. |
| `Serialize(score)`, `Parse(text)` | `"267/350"` and back; `Parse` follows the spec's algorithm. |
| `Aggregate(scores)` | Mean of one or more scores, rounded half up. |
| `ToScale(score, max)`, `ToScaleRat` | Exact `*big.Rat` on a scale with maximum `max` (a decimal string, or a `*big.Rat`). |
| `FromScale(value, max)`, `FromScaleRat` | Score for a value on a scale: `max(1, roundHalfUp(350 * value / max))`, with `0 <= value <= max` and `max > 0`. |
| `HalfStars`, `QuarterStars`, `TenPoint`, `HundredPoint` | Rounded variants (`*big.Rat`, and an `int` for the last). |
| `RoundHalfUp(x)`, `ToFixed(x, places)` | Round half up to a `*big.Int`; fixed-decimal string, half up. |
| `ParseDecimal(s)` | A plain decimal string (`"7.5"`, `"-0.01"`, `"1e-3"`) as an exact `*big.Rat`. |
| `ErrC3L` | Every error wraps it: `errors.Is(err, c3l.ErrC3L)`. |

## Test

```
cd impl/go
go vet ./...
go test ./...
```

`TestVectors` replays every case in `vectors/c3l-vectors.json` (4041 cases). Inputs that are not
Go integers (a string, `null`, `267.5`) cannot be passed to the typed functions, so for those the
test only checks that the vector expects a rejection.
