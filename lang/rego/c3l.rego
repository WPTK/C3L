# C3L, a 350-point rating scale, in Open Policy Agent Rego. Maintained by WPTK, MIT license.
# Spec: https://wptk.github.io/C3L/spec/
#
# Every function is undefined for input it rejects, except is_valid, which is
# true or false. All arithmetic is integer arithmetic: "round" is round half up,
# round(a/b) = floor((2a + b) / (2b)).
package org.wptk.c3l

import rego.v1

min_score := 1

max_score := 350

band_width := 70

bands := ["Poor", "Fair", "Average", "Good", "Excellent"]

serialized_pattern := `^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$`

# Whole-number quotient of two positive integers.
idiv(a, b) := (a - (a % b)) / b

# Round half up: floor((2a + b) / (2b)).
round_half_up(a, b) := idiv((2 * a) + b, 2 * b)

# A score is an integer from 1 to 350.
default is_valid(_) := false

is_valid(score) if {
	is_number(score)
	round(score) == score
	score >= min_score
	score <= max_score
}

# Band name; band number is ceil(score / 70).
band(score) := bands[idiv(score + band_width - 1, band_width) - 1] if is_valid(score)

serialize(score) := sprintf("%d/%d", [score, max_score]) if is_valid(score)

parse(text) := to_number(split(text, "/")[0]) if {
	is_string(text)
	regex.match(serialized_pattern, text)
}

# Mean of one or more scores, rounded half up.
aggregate(scores) := round_half_up(sum(scores), count(scores)) if {
	is_array(scores)
	count(scores) > 0
	every score in scores {
		is_valid(score)
	}
}

# 5-star value in half-star steps, as a string with one decimal.
half_stars(score) := sprintf("%d.%d", [idiv(units * 5, 10), (units * 5) % 10]) if {
	is_valid(score)
	units := round_half_up(10 * score, max_score)
}

# 5-star value in quarter-star steps, clamped to 0.25 through 5.00, two decimals.
quarter_stars(score) := sprintf("%d.%02d", [idiv(hundredths, 100), hundredths % 100]) if {
	is_valid(score)
	units := min([20, max([1, round_half_up(20 * score, max_score)])])
	hundredths := units * 25
}

# 10-point value with one decimal.
ten_point(score) := sprintf("%d.%d", [idiv(tenths, 10), tenths % 10]) if {
	is_valid(score)
	tenths := round_half_up(100 * score, max_score)
}

# 100-point value as an integer string.
hundred_point(score) := sprintf("%d", [round_half_up(100 * score, max_score)]) if is_valid(score)
