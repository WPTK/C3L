---
title: "C3L: The 350-Star Rating System"
abbrev: "C3L"
docname: draft-wptk-c3l-00
category: info
ipr: trust200902
submissiontype: independent
area: General
keyword:
  - rating
  - score
stand_alone: yes
pi: [toc, sortrefs, symrefs]

author:
- org: WPTK

normative:
  RFC5234:

informative:
  C3L-ORIGINAL:
    title: "The 350-Star Rating System"
    target: https://wptk.org/350.html
    author:
    - org: WPTK
  C3L-REFIMPL:
    title: "C3L reference implementation (Python)"
    target: https://github.com/WPTK/C3L
    author:
    - org: WPTK

--- abstract

C3L is a rating scale with 350 points. This document defines the valid scores and the five bands they fall in, a text serialization ("267/350") and its parser, how several scores are aggregated, and how a score is converted to and from 5-star, 10-point, 100-point and other scales.

--- middle

# Introduction

This section is non-normative.

The usual rating scales have 3, 5, 10 or 100 points. Each one pushes a rater into a few fixed categories. C3L has 350 points. It was first described in {{C3L-ORIGINAL}}, and this document is the precise version of that page: what counts as a score, how to write one down, and how to turn one into the scales that everyone else uses.

## Why 350 Points {#why-350}

The original proposal gives four reasons:

* Psychological effect. An unusual number breaks the habits that come with familiar scales, so the rater has to think about the rating.
* Enhanced granularity. With 350 discrete points a rater can express small differences. Or just be difficult.
* Comparative depth. Closely rated items can be told apart, which reduces clustering.
* Entertainment value. Somebody has to explain the difference between a 78-star rating and a 103-star rating.

## The Name {#name}

350 in Roman numerals is CCCL: three Cs and an L. "C3L" is short for that. The scale is also called the 350-star rating system.

## Disclaimer {#disclaimer}

The original proposal closes by describing itself as having "absolutely no backing for it" and "no academic standing outside of unrelated degrees", from "someone who likes books but hates stars". This document keeps that standing. It is exact about the arithmetic and makes no claim that 350 points measure anything better than 5 do.

# Terminology and Conventions {#terminology}

C3L score (or just score):
: An integer from 1 to 350, both inclusive. {{valid-scores}} states the requirements.

band:
: One of the five named ranges of scores defined in {{bands}}.

rater:
: The person or program that assigns a score to something.

reference scale:
: Any other rating scale that runs from 0 to a maximum greater than 0. The maximum is called M, and a value on the scale is called S. The 5-star scale is a reference scale with a maximum of 5. A value on a reference scale is not a C3L score: it can be 0 and it can have decimals.

round:
: To round a number x is to take the largest integer that is less than or equal to x + 0.5. Exact halves go up: 262.5 rounds to 263{::comment}@ round_half_up('262.5'){:/comment}, and 2.5 rounds to 3{::comment}@ round_half_up('2.5'){:/comment}. Every use of "round" in this document has this meaning.

Many programming languages round exact halves to the nearest even integer by default, which turns 262.5 into 262. That is not rounding as defined here.

In this document, "/" is division, "*" is multiplication, and "digit" means an ASCII digit (U+0030 to U+0039).

## Requirements Language {#requirements-language}

{::boilerplate bcp14-tagged}

Sections marked non-normative, notes and examples contain no requirements.

# Scores and Bands {#scores-and-bands}

## Valid Scores {#valid-scores}

A C3L score MUST be an integer. It MUST NOT be less than 1 and MUST NOT be greater than 350.

0 is not a score. There is no way to give something no stars.

A score MUST NOT have a fractional part. Any calculation defined in this document that produces a score, including aggregation ({{aggregation}}) and conversion from a reference scale ({{from-reference-scale}}), rounds its result to an integer.

## Bands {#bands}

Each score falls in exactly one of five bands. Each band covers 70 scores.

| Number | Band | Lowest score | Highest score |
|-------:|:-----|-------------:|--------------:|
| 1 | Poor | 1{::comment}@ band_range('Poor')[0]{:/comment} | 70{::comment}@ band_range('Poor')[1]{:/comment} |
| 2 | Fair | 71{::comment}@ band_range('Fair')[0]{:/comment} | 140{::comment}@ band_range('Fair')[1]{:/comment} |
| 3 | Average | 141{::comment}@ band_range('Average')[0]{:/comment} | 210{::comment}@ band_range('Average')[1]{:/comment} |
| 4 | Good | 211{::comment}@ band_range('Good')[0]{:/comment} | 280{::comment}@ band_range('Good')[1]{:/comment} |
| 5 | Excellent | 281{::comment}@ band_range('Excellent')[0]{:/comment} | 350{::comment}@ band_range('Excellent')[1]{:/comment} |
{: #band-table title="The five bands"}

The band names and their ranges are normative. The descriptions below come from the original proposal and are guidance for raters only.

Poor:
: Significant flaws, low satisfaction, font hurt brain, possibly made you question life choices.

Fair:
: Below average, full of errors, yet still weirdly charming, like a movie so bad it's good.

Average:
: Meets basic expectations, neutral satisfaction, the oatmeal of ratings: filling but forgettable.

Good:
: Exceeds expectations, genuinely enjoyable, would probably recommend but might not remember it exists.

Excellent:
: Superior quality, outstanding performance, made you feel like you discovered gravity or invented your own complex rating system.

## Finding the Band {#finding-the-band}

To find the band of a score W:

1. Let n be W / 70, rounded up to the nearest integer.
2. Return the band whose number in {{band-table}} is n.

70 / 70 is exactly 1, so 70 is Poor{::comment}@ band(70){:/comment}. 71 / 70 is a little more than 1 and goes up to 2, so 71 is Fair{::comment}@ band(71){:/comment}. In the same way 140 is Fair{::comment}@ band(140){:/comment} and 141 is Average{::comment}@ band(141){:/comment}, 210 is Average{::comment}@ band(210){:/comment} and 211 is Good{::comment}@ band(211){:/comment}, and 280 is Good{::comment}@ band(280){:/comment} and 281 is Excellent{::comment}@ band(281){:/comment}.

# Entering a Score {#entering}

## Input Methods {#input-methods}

A rater can enter a score in three ways:

Number input:
: The rater types the score as a number.

Slider:
: The rater drags a control along a track that runs from 1 to 350.

Incremental selector:
: The rater moves the score up or down in fixed steps, for example with plus and minus buttons.

Whichever method is used, the value that an input control hands on MUST be a C3L score as defined in {{valid-scores}}. In particular:

* A number input MUST NOT accept 0, a number greater than 350, a negative number, or a number with a fractional part. It MUST NOT quietly change such an entry into a valid score; the rater has to correct it.
* A slider MUST have a lowest position of 1, a highest position of 350, and a step of 1.
* An incremental selector MUST move in whole-number steps, MUST NOT go below 1 and MUST NOT go above 350.

An input control SHOULD show the band of the current score, and MAY show the five bands as labeled segments of the track.

## The Quiz {#quiz}

This section is non-normative.

The original proposal offers five questions to help a rater settle on a score:

1. Story development. Did the plot unfold gracefully or trip over itself?
2. Character depth. Were they cardboard cutouts or oddly relatable human beings?
3. Pacing. Was it a sprint, a marathon, or a belly-crawl over glass?
4. Originality. Did this break new ground, or was it a pile of tropes?
5. Overall enjoyment. Would you repeat it voluntarily or under duress?

The questions have no point weights, and no calculation turns the answers into a score. They are there to make the rater think. The score is still whatever the rater says it is.

# Serialization {#serialization}

A C3L score is written as text in the form "267/350": the score, a slash, and 350.

The syntax is given in ABNF {{RFC5234}}. The rule DIGIT is defined in {{RFC5234}}.

~~~ abnf
c3l-string   = score "/" "350"

score        = one-digit / two-digits / three-digits
one-digit    = %x31-39                       ; 1 to 9
two-digits   = %x31-39 DIGIT                 ; 10 to 99
three-digits = ( %x31-32 DIGIT DIGIT )       ; 100 to 299
             / ( "3" %x30-34 DIGIT )         ; 300 to 349
             / "350"                         ; 350
~~~

The ABNF and the parsing algorithm in {{parsing}} accept the same strings.

## Serializing {#serializing}

To serialize a C3L score W:

1. Let digits be W in base ten, using ASCII digits, with no leading zeros, no sign and no decimal point.
2. Return the concatenation of digits, U+002F (/), and "350".

A program that writes C3L scores as text MUST produce exactly this output. It MUST NOT add spaces, pad the number with zeros, or use any denominator other than 350.

## Parsing {#parsing}

To parse a C3L score from a string input:

1. If input does not contain exactly one U+002F (/) code point, return failure.
2. Let numerator be the part of input before the U+002F (/), and let denominator be the part after it.
3. If denominator is not exactly "350", return failure.
4. If numerator is the empty string, or contains a code point that is not an ASCII digit, return failure.
5. If the first code point of numerator is U+0030 (0), return failure.
6. If numerator is more than three code points long, return failure.
7. Let value be numerator interpreted as a base-ten integer.
8. If value is greater than 350, return failure.
9. Return value.

A parser MUST return failure for every string that this algorithm fails on. It MUST NOT trim whitespace, accept other digits, or repair the input in any other way.

The check for a leading U+0030 (0) rejects both "0/350" and numbers with leading zeros such as "0267/350". Because the denominator has to match "350" exactly, "267/5", "267/0350" and "267/350.0" all fail.

| Input | Result | Why |
|:------|:-------|:----|
| "267/350" | 267{::comment}@ parse('267/350'){:/comment} | |
| "1/350" | 1{::comment}@ parse('1/350'){:/comment} | |
| "350/350" | 350{::comment}@ parse('350/350'){:/comment} | |
| "0/350" | failure{::comment}@ parse_result('0/350'){:/comment} | 0 is not a score |
| "0267/350" | failure{::comment}@ parse_result('0267/350'){:/comment} | Leading zero |
| "351/350" | failure{::comment}@ parse_result('351/350'){:/comment} | Greater than 350 |
| "267/100" | failure{::comment}@ parse_result('267/100'){:/comment} | Denominator is not 350 |
| "267" | failure{::comment}@ parse_result('267'){:/comment} | No slash |
| "267 / 350" | failure{::comment}@ parse_result('267 / 350'){:/comment} | Spaces |
| "267.0/350" | failure{::comment}@ parse_result('267.0/350'){:/comment} | Decimal point |
{: #parse-examples title="Parsing examples"}

# Aggregation {#aggregation}

Several scores for the same thing are combined into one by taking their mean.

To aggregate a list of scores:

1. If the list is empty, return failure.
2. Let sum be the sum of the items in the list.
3. Let count be the number of items in the list.
4. Return sum / count, rounded.

The result of this algorithm is a C3L score. A program MUST NOT present an aggregate as a C3L score with a fractional part: there is no "273.5/350".

The mean MUST be rounded once, after the division. A program SHOULD aggregate the original scores, because an aggregate of aggregates can differ from the aggregate of the scores behind them.

The mean of 267 and 280 is 273.5, which lands exactly on a half and goes up: the aggregate is 274{::comment}@ aggregate([267, 280]){:/comment}.

The mean of 70 and 71 is 70.5, so the aggregate is 71{::comment}@ aggregate([70, 71]){:/comment}. One Poor{::comment}@ band(70){:/comment} score and one Fair{::comment}@ band(71){:/comment} score aggregate to Fair{::comment}@ band(aggregate([70, 71])){:/comment}.

The mean of 267, 300 and 141 is exactly 236{::comment}@ aggregate([267, 300, 141]){:/comment}.

# Conversion {#conversion}

## To a Reference Scale {#to-reference-scale}

To convert a score W to a reference scale with maximum M:

1. If M is not greater than 0, return failure.
2. Return W * M / 350.

The result is a value on the reference scale, not a C3L score, so it can have decimals. The algorithm itself does not round. A program that shows the result with a fixed number of decimals MUST round at the last decimal shown, with exact halves going up.

W / 350 is the score normalized to the range 0 to 1. The original proposal calls it p.

## From a Reference Scale {#from-reference-scale}

To convert a value S on a reference scale with maximum M to a C3L score:

1. If M is not greater than 0, return failure.
2. If S is less than 0 or greater than M, return failure.
3. Let W be 350 * (S / M), rounded.
4. If W is less than 1, set W to 1.
5. Return W.

The result is always a C3L score. The floor of 1 in step 4 exists because a reference scale can hold 0 and C3L cannot.

7.5 on a 10-point scale is 350 * 0.75 = 262.5, which goes up to 263{::comment}@ from_scale('7.5', 10){:/comment}.

0 stars on a 5-star scale is 350 * 0 = 0, which is raised to 1{::comment}@ from_scale(0, 5){:/comment}.

## Common Reference Scales {#common-scales}

{{scale-table}} applies the two algorithms above to six common scales. The last column converts a score of 267 and shows two decimals.

| Scale | M | From C3L | To C3L, before rounding | 267 is |
|:------|--:|:---------|:------------------------|-------:|
| 5-star | 5 | W / 70 | 70 * S | 3.81{::comment}@ to_fixed(to_scale(267, 5), 2){:/comment} |
| 10-point (IMDb-style) | 10 | W / 35 | 35 * S | 7.63{::comment}@ to_fixed(to_scale(267, 10), 2){:/comment} |
| 100-point (Metacritic-style) | 100 | W / 3.5 | 3.5 * S | 76.29{::comment}@ to_fixed(to_scale(267, 100), 2){:/comment} |
| Percentage | 100 | W / 3.5, with a percent sign | 3.5 * S | 76.29{::comment}@ to_fixed(to_scale(267, 100), 2){:/comment}% |
| 4.0 scale (GPA-style) | 4 | W / 87.5 | 87.5 * S | 3.05{::comment}@ to_fixed(to_scale(267, 4), 2){:/comment} |
| 3-star | 3 | 3 * W / 350 | 350 * S / 3 | 2.29{::comment}@ to_fixed(to_scale(267, 3), 2){:/comment} |
{: #scale-table title="Common reference scales"}

# Rounded Variants {#rounded-variants}

Most sites that show stars show them in fixed steps. This section defines four common displays. Each takes a score W and returns a value on a reference scale.

## 5-Star with Half-Stars {#half-stars}

To find the half-star value of a score W:

1. Let stars be W / 70.
2. Return (stars * 2, rounded) / 2.

The result is one of 0, 0.5, 1.0 and so on up to 5.0.

Scores from 1 to 17{::comment}@ max(w for w in range(1, 351) if half_stars(w) == 0){:/comment} have a half-star value of 0. That 0 is a value on the 5-star scale. It is not a C3L score, and converting it back gives 1{::comment}@ from_scale(0, 5){:/comment}.

## 5-Star with Quarter-Stars {#quarter-stars}

This is the StoryGraph-style display: steps of 0.25, a lowest value of 0.25 and a highest value of 5.00.

To find the quarter-star value of a score W:

1. Let stars be W / 70.
2. Let quarters be (stars * 4, rounded) / 4.
3. If quarters is less than 0.25, set quarters to 0.25.
4. If quarters is greater than 5.00, set quarters to 5.00.
5. Return quarters.

The clamp in step 3 only changes the result for scores from 1{::comment}@ min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0){:/comment} to 8{::comment}@ max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0){:/comment}, which would otherwise come out as 0.00. A score of 9 already reaches 0.25{::comment}@ to_fixed(quarter_stars(9), 2){:/comment} by rounding. The clamp in step 4 never changes the result, because the highest score, 350, is exactly 5.00{::comment}@ to_fixed(quarter_stars(350), 2){:/comment}.

## 10-Point with One Decimal {#ten-point}

To find the one-decimal 10-point value of a score W:

1. Let points be W / 35.
2. Return (points * 10, rounded) / 10.

## 100-Point Integer {#hundred-point}

To find the integer 100-point value of a score W:

1. Let points be W / 3.5.
2. Return points, rounded.

For an integer W, none of the four variants in this section ever has to round an exact half. The rule that halves go up only decides results in {{aggregation}} and {{from-reference-scale}}.

# Worked Examples {#examples}

This section is non-normative.

## A Score of 267 {#example-267}

Take a score of 267.

* It is a valid score: an integer from 1 to 350.
* 267 / 70 is about 3.81, which goes up to 4, so its band is number 4, Good{::comment}@ band(267){:/comment} (211{::comment}@ band_range('Good')[0]{:/comment} to 280{::comment}@ band_range('Good')[1]{:/comment}).
* It serializes as "267/350{::comment}@ serialize(267){:/comment}".

On the common reference scales, to two decimals:

* 5-star: 267 / 70 = 3.81{::comment}@ to_fixed(to_scale(267, 5), 2){:/comment}
* 10-point: 267 / 35 = 7.63{::comment}@ to_fixed(to_scale(267, 10), 2){:/comment}
* 100-point: 267 / 3.5 = 76.29{::comment}@ to_fixed(to_scale(267, 100), 2){:/comment}
* Percentage: 76.29{::comment}@ to_fixed(to_scale(267, 100), 2){:/comment}%
* 4.0 scale: 267 / 87.5 = 3.05{::comment}@ to_fixed(to_scale(267, 4), 2){:/comment}
* 3-star: 3 * 267 / 350 = 2.29{::comment}@ to_fixed(to_scale(267, 3), 2){:/comment}

The rounded variants:

* Raw 5-star value: 267 / 70 is approximately 3.8143{::comment}@ to_fixed(to_scale(267, 5), 4){:/comment}
* Half-stars: 2 times the raw value is approximately 7.6286{::comment}@ to_fixed(to_scale(267, 5) * 2, 4){:/comment}, which rounds to 8{::comment}@ round_half_up(to_scale(267, 5) * 2){:/comment}, and 8 / 2 = 4.0{::comment}@ to_fixed(half_stars(267), 1){:/comment}
* Quarter-stars: 4 times the raw value is approximately 15.2571{::comment}@ to_fixed(to_scale(267, 5) * 4, 4){:/comment}, which rounds to 15{::comment}@ round_half_up(to_scale(267, 5) * 4){:/comment}, and 15 / 4 = 3.75{::comment}@ to_fixed(quarter_stars(267), 2){:/comment}
* 10-point with one decimal: 267 / 35 is approximately 7.6286{::comment}@ to_fixed(to_scale(267, 10), 4){:/comment}, shown as 7.6{::comment}@ to_fixed(ten_point(267), 1){:/comment}
* 100-point integer: 267 / 3.5 is approximately 76.2857{::comment}@ to_fixed(to_scale(267, 100), 4){:/comment}, shown as 76{::comment}@ hundred_point(267){:/comment}

## Coming Back from Another Scale {#example-round-trip}

Rounded displays lose information, so a round trip does not always return the starting score.

* 7.5 out of 10 converts to 350 * 0.75 = 262.5, which is 263{::comment}@ from_scale('7.5', 10){:/comment}.
* 267 shows as 3.75{::comment}@ to_fixed(quarter_stars(267), 2){:/comment} quarter-stars. Converting 3.75 stars back gives 350 * 0.75 = 262.5, which is 263{::comment}@ from_scale(quarter_stars(267), 5){:/comment}, not 267. Both are Good{::comment}@ band(from_scale(quarter_stars(267), 5)){:/comment}.
* 267 shows as 4.0{::comment}@ to_fixed(half_stars(267), 1){:/comment} half-stars. Converting 4 stars back gives 280{::comment}@ from_scale(half_stars(267), 5){:/comment}.
* 267 shows as 76{::comment}@ hundred_point(267){:/comment} out of 100. Converting 76 back gives 266{::comment}@ from_scale(hundred_point(267), 100){:/comment}.

## The Bottom of the Scale {#example-bottom}

* A score of 5 is 5 / 70, approximately 0.0714{::comment}@ to_fixed(to_scale(5, 5), 4){:/comment} stars. Rounded to quarter-stars that is 0.00, and the clamp raises it to 0.25{::comment}@ to_fixed(quarter_stars(5), 2){:/comment}. The same happens for every score from 1 to 8.
* Converting 0.25 stars back gives 350 * 0.05 = 17.5, which is 18{::comment}@ from_scale('0.25', 5){:/comment}.
* Converting 0 on any reference scale gives 1{::comment}@ from_scale(0, 100){:/comment}, never 0.

## Aggregates on a Half {#example-aggregates}

* 267 and 280: mean 273.5, aggregate 274{::comment}@ aggregate([267, 280]){:/comment}.
* 1 and 2: mean 1.5, aggregate 2{::comment}@ aggregate([1, 2]){:/comment}.
* 262 and 263: mean 262.5, aggregate 263{::comment}@ aggregate([262, 263]){:/comment}.
* 1 and 350: mean 175.5, aggregate 176{::comment}@ aggregate([1, 350]){:/comment}.

# Conformance {#conformance-classes}

This document defines requirements for four kinds of thing.

Conforming C3L score:
: A value that meets the requirements of {{valid-scores}}.

Conforming C3L string:
: A string for which the parsing algorithm in {{parsing}} does not return failure.

Conforming C3L producer:
: A program that writes scores as text. Everything it writes as a score MUST be a conforming C3L string, produced as described in {{serializing}}. If it offers input controls, they MUST meet the requirements of {{input-methods}}.

Conforming C3L processor:
: A program that reads, combines or converts scores. It MUST parse as described in {{parsing}}, aggregate as described in {{aggregation}}, and convert as described in {{conversion}} and {{rounded-variants}}, for each of those operations that it supports. It MUST round as defined in {{terminology}} wherever those sections say "rounded".

A program MAY implement the algorithms in this document in any way, as long as the results are the same as the results of the algorithms as written.

A reference implementation in Python, with tests for every example in this document, is available {{C3L-REFIMPL}}.

# Security Considerations {#security}

A parser that accepts more than the syntax in {{serialization}}, or repairs its input, can read the same text as different scores in different programs. The requirement in {{parsing}} that a parser fail on every string the algorithm fails on, and that it neither trim whitespace nor accept other digits, keeps the reading of a serialized score the same everywhere.

Rounding half to even instead of half up changes results at exact halves, for example 262.5 and 273.5. Two programs that differ in this way produce different scores from the same input. {{terminology}} defines the rounding that every program is to use.

A score is a number chosen by a rater. This document defines no way to check that a score was given honestly, and no protection against a rater who gives many scores. Aggregation ({{aggregation}}) takes the mean of the scores it is given, so a single score of 1 or 350 moves the result.

# IANA Considerations {#iana}

This document has no IANA actions.
