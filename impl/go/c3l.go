// Package c3l is a port of the C3L reference implementation: the 350-point rating scale.
//
// Spec: https://wptk.github.io/C3L/spec/
// Copyright (c) WPTK. MIT license.
//
// All arithmetic is exact (integers and math/big rationals). "Round" always means round half
// up; no floating point and no language rounding is used. Values on other scales are
// *big.Rat, and decimal inputs are strings such as "7.5".
package c3l

import (
	"errors"
	"fmt"
	"math/big"
	"regexp"
	"strconv"
	"strings"
)

// Constants of the scale.
const (
	MinScore  = 1
	MaxScore  = 350
	BandWidth = 70
)

// Bands holds the band names, lowest first.
var Bands = [5]string{"Poor", "Fair", "Average", "Good", "Excellent"}

// ErrC3L is wrapped by every error this package returns: errors.Is(err, ErrC3L) is true for
// anything that is not a valid C3L score, string or input.
var ErrC3L = errors.New("c3l")

func fail(format string, args ...any) error {
	return fmt.Errorf("%w: %s", ErrC3L, fmt.Sprintf(format, args...))
}

var (
	bigTwo = big.NewInt(2)
	ten    = big.NewInt(10)
	// The 350 score divisor, used to turn a score into a fraction of the scale.
	maxScoreRat = new(big.Rat).SetInt64(MaxScore)
	decimalRE   = regexp.MustCompile(`^([+-]?)([0-9]+)(?:\.([0-9]+))?(?:[eE]([+-]?[0-9]+))?$`)
)

const maxExponent = 1000

// ParseDecimal reads a plain decimal string such as "7.5", "-0.01" or "1e-3" as an exact
// rational. Anything else (a fraction "1/2", a hex or underscore form, NaN) is an error.
func ParseDecimal(s string) (*big.Rat, error) {
	m := decimalRE.FindStringSubmatch(s)
	if m == nil {
		return nil, fail("not a decimal number: %q", s)
	}
	sign, whole, frac, exp := m[1], m[2], m[3], m[4]
	power := -len(frac)
	if exp != "" {
		e, err := strconv.Atoi(exp)
		if err != nil || e > maxExponent || e < -maxExponent {
			return nil, fail("exponent out of range: %q", s)
		}
		power += e
	}
	num, _ := new(big.Int).SetString(whole+frac, 10)
	if sign == "-" {
		num.Neg(num)
	}
	scale := new(big.Int).Exp(ten, big.NewInt(int64(abs(power))), nil)
	if power >= 0 {
		return new(big.Rat).SetInt(num.Mul(num, scale)), nil
	}
	return new(big.Rat).SetFrac(num, scale), nil
}

func abs(n int) int {
	if n < 0 {
		return -n
	}
	return n
}

// RoundHalfUp rounds x to the nearest integer, with exact halves going up.
func RoundHalfUp(x *big.Rat) *big.Int {
	// floor((2n + d) / (2d)); Div is Euclidean, which is floor for a positive divisor.
	n := new(big.Int).Mul(x.Num(), bigTwo)
	n.Add(n, x.Denom())
	d := new(big.Int).Mul(x.Denom(), bigTwo)
	return n.Div(n, d)
}

// ToFixed formats x with a fixed count of decimals, rounding half up.
func ToFixed(x *big.Rat, places int) (string, error) {
	if places < 0 {
		return "", fail("places must be 0 or more")
	}
	scale := new(big.Int).Exp(ten, big.NewInt(int64(places)), nil)
	scaled := RoundHalfUp(new(big.Rat).Mul(x, new(big.Rat).SetInt(scale)))
	sign := ""
	if scaled.Sign() < 0 {
		sign = "-"
		scaled.Neg(scaled)
	}
	digits := scaled.String()
	if len(digits) < places+1 {
		digits = strings.Repeat("0", places+1-len(digits)) + digits
	}
	if places == 0 {
		return sign + digits, nil
	}
	return sign + digits[:len(digits)-places] + "." + digits[len(digits)-places:], nil
}

// IsValid reports whether score is an integer from 1 to 350.
func IsValid(score int) bool {
	return score >= MinScore && score <= MaxScore
}

// Validate returns score unchanged if it is valid, else an error.
func Validate(score int) (int, error) {
	if !IsValid(score) {
		return 0, fail("not a valid C3L score (integer 1 to 350): %d", score)
	}
	return score, nil
}

// Band returns the name of the band a score falls in.
func Band(score int) (string, error) {
	if _, err := Validate(score); err != nil {
		return "", err
	}
	return Bands[(score-1)/BandWidth], nil
}

// BandRange returns the lowest and highest score of a band, both inclusive.
func BandRange(name string) (low, high int, err error) {
	for i, b := range Bands {
		if b == name {
			return i*BandWidth + 1, (i + 1) * BandWidth, nil
		}
	}
	return 0, 0, fail("not a band: %q", name)
}

// Serialize returns a score as "<score>/350".
func Serialize(score int) (string, error) {
	if _, err := Validate(score); err != nil {
		return "", err
	}
	return strconv.Itoa(score) + "/" + strconv.Itoa(MaxScore), nil
}

// Parse reads a serialized C3L score. It follows the spec's algorithm step by step.
func Parse(text string) (int, error) {
	parts := strings.Split(text, "/")
	if len(parts) != 2 {
		return 0, fail("expected exactly one '/': %q", text)
	}
	numerator, denominator := parts[0], parts[1]
	if denominator != "350" {
		return 0, fail("denominator must be exactly '350': %q", text)
	}
	if numerator == "" {
		return 0, fail("numerator must be ASCII digits only: %q", text)
	}
	for i := 0; i < len(numerator); i++ {
		if numerator[i] < '0' || numerator[i] > '9' {
			return 0, fail("numerator must be ASCII digits only: %q", text)
		}
	}
	if numerator[0] == '0' {
		return 0, fail("numerator must not be 0 or start with 0: %q", text)
	}
	if len(numerator) > 3 {
		return 0, fail("numerator is too long: %q", text)
	}
	value, _ := strconv.Atoi(numerator)
	if value > MaxScore {
		return 0, fail("numerator is over 350: %q", text)
	}
	return value, nil
}

// Aggregate returns the mean of one or more scores, rounded half up to a whole C3L score.
func Aggregate(scores []int) (int, error) {
	sum := int64(0)
	for _, s := range scores {
		if _, err := Validate(s); err != nil {
			return 0, err
		}
		sum += int64(s)
	}
	if len(scores) == 0 {
		return 0, fail("cannot aggregate an empty list of scores")
	}
	mean := big.NewRat(sum, int64(len(scores)))
	return int(RoundHalfUp(mean).Int64()), nil
}

func maximum(max *big.Rat) error {
	if max.Sign() <= 0 {
		return fail("scale maximum must be greater than 0: %s", max.RatString())
	}
	return nil
}

// ToScaleRat converts a score to a scale with the given maximum. Exact, not rounded.
func ToScaleRat(score int, max *big.Rat) (*big.Rat, error) {
	if _, err := Validate(score); err != nil {
		return nil, err
	}
	if err := maximum(max); err != nil {
		return nil, err
	}
	r := new(big.Rat).SetFrac64(int64(score), MaxScore)
	return r.Mul(r, max), nil
}

// ToScale is ToScaleRat with the maximum given as a decimal string.
func ToScale(score int, max string) (*big.Rat, error) {
	m, err := ParseDecimal(max)
	if err != nil {
		return nil, err
	}
	return ToScaleRat(score, m)
}

// FromScaleRat converts a value S on a scale with maximum M to a C3L score:
// W = 350 * (S / M), rounded half up, with a floor of 1.
func FromScaleRat(value, max *big.Rat) (int, error) {
	if err := maximum(max); err != nil {
		return 0, err
	}
	if value.Sign() < 0 || value.Cmp(max) > 0 {
		return 0, fail("value %s is outside 0 to %s", value.RatString(), max.RatString())
	}
	w := new(big.Rat).Mul(maxScoreRat, value)
	w.Quo(w, max)
	score := int(RoundHalfUp(w).Int64())
	if score < MinScore {
		score = MinScore
	}
	return score, nil
}

// FromScale is FromScaleRat with the value and the maximum given as decimal strings.
func FromScale(value, max string) (int, error) {
	m, err := ParseDecimal(max)
	if err != nil {
		return 0, err
	}
	s, err := ParseDecimal(value)
	if err != nil {
		return 0, err
	}
	return FromScaleRat(s, m)
}

// roundTo rounds x to a multiple of 1/steps, half up, and returns the result as a rational.
func roundTo(x *big.Rat, steps int64) *big.Rat {
	scaled := new(big.Rat).Mul(x, new(big.Rat).SetInt64(steps))
	return new(big.Rat).SetFrac(RoundHalfUp(scaled), big.NewInt(steps))
}

// HalfStars returns the 5-star value in half-star steps (0, 0.5, ... 5.0).
func HalfStars(score int) (*big.Rat, error) {
	x, err := ToScale(score, "5")
	if err != nil {
		return nil, err
	}
	return roundTo(x, 2), nil
}

// QuarterStars returns the 5-star value in quarter-star steps, clamped to 0.25 through 5.00.
func QuarterStars(score int) (*big.Rat, error) {
	x, err := ToScale(score, "5")
	if err != nil {
		return nil, err
	}
	r := roundTo(x, 4)
	if low := big.NewRat(1, 4); r.Cmp(low) < 0 {
		return low, nil
	}
	if high := big.NewRat(5, 1); r.Cmp(high) > 0 {
		return high, nil
	}
	return r, nil
}

// TenPoint returns the 10-point value with one decimal, such as 7.6.
func TenPoint(score int) (*big.Rat, error) {
	x, err := ToScale(score, "10")
	if err != nil {
		return nil, err
	}
	return roundTo(x, 10), nil
}

// HundredPoint returns the 100-point value as an integer, such as 76.
func HundredPoint(score int) (int, error) {
	x, err := ToScale(score, "100")
	if err != nil {
		return 0, err
	}
	return int(RoundHalfUp(x).Int64()), nil
}
