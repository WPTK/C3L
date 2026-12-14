// C3L, a 350-point rating scale, in CUE. Maintained by WPTK, MIT license.
// Spec: https://wptk.github.io/C3L/spec/
//
// CUE has no functions, so each operation is a definition with an input field
// and an out field: (#Band & {score: 211}).out. All arithmetic is integer
// arithmetic. "Round" is round half up, round(a/b) = floor((2a + b) / (2b)).
package c3l

import (
	"list"
	"strconv"
	"strings"
)

// A score is an integer from 1 to 350.
#Score: int & >=1 & <=350

// A serialized score is "N/350" with N from 1 to 350, no whitespace.
#Serialized: =~"^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$"

#Band: "Poor" | "Fair" | "Average" | "Good" | "Excellent"

// Each band and the scores in it, both ends included. Band number is ceil(score / 70).
#BandRanges: [
	{band: "Poor", min: 1, max: 70},
	{band: "Fair", min: 71, max: 140},
	{band: "Average", min: 141, max: 210},
	{band: "Good", min: 211, max: 280},
	{band: "Excellent", min: 281, max: 350},
]

// ok is true if x is a valid score, for any x.
#IsValid: {
	x:  _
	ok: (x & #Score) != _|_
}

// Band name of a score.
#BandOf: {
	score: #Score
	out:   [for r in #BandRanges if score >= r.min && score <= r.max {r.band}][0]
}

#Serialize: {
	score: #Score
	out:   "\(score)/350"
}

// ok is true if text is a serialized score, for any text. out is the score.
#Parse: {
	text: _
	ok:   (text & #Serialized) != _|_
	if ok {
		out: strconv.Atoi(strings.Split(text, "/")[0])
	}
}

// Round half up: floor((2a + b) / (2b)).
#Round: {
	a:   int
	b:   int & >0
	out: div(2*a+b, 2*b)
}

// ok is true if scores is a non-empty list of valid scores. out is their mean, rounded.
#Aggregate: {
	scores: _
	ok:     (scores & [#Score, ...#Score]) != _|_
	if ok {
		out: (#Round & {a: list.Sum(scores), b: len(scores)}).out
	}
}

// The four rounded variants, as the strings the vectors use.
#Rounded: {
	score: #Score

	_halves:   (#Round & {a: 10 * score, b: 350}).out
	_quarters: list.Min([20, list.Max([1, (#Round & {a: 20 * score, b: 350}).out])])
	_tenths:   (#Round & {a: 100 * score, b: 350}).out

	half_stars:    "\(div(_halves*5, 10)).\(mod(_halves*5, 10))"
	quarter_stars: "\(div(_quarters*25, 100)).\((#TwoDigits & {n: mod(_quarters*25, 100)}).out)"
	ten_point:     "\(div(_tenths, 10)).\(mod(_tenths, 10))"
	hundred_point: "\(_tenths)"
}

#TwoDigits: {
	n: int & >=0 & <=99
	out: [if n < 10 {"0\(n)"}, "\(n)"][0]
}

// A record, matching schema/c3l-record.schema.json. The band, when given, has to
// be the band of the score; the serialized form, when given, has to be the score.
#Record: {
	title:       string & !=""
	score:       #Score
	serialized?: #Serialized & "\(score)/350"
	band?:       #Band & (#BandOf & {"score": score}).out
	authors?: [string & !="", ...string & !=""]
	dates?: [=~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", ...=~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"]
	review?: string
}
