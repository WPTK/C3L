---
eip: 0
title: C3L, the 350-star rating system
description: A rating scale with 350 points, its five bands, a text serialization and conversion to other scales
author: WPTK (@WPTK)
discussions-to: https://ethereum-magicians.org/t/c3l-the-350-star-rating-system/0000
status: Draft
type: Informational
created: @BUILD_DATE@
---

## Abstract

C3L is a rating scale with 350 points. This document defines the valid scores and the five bands they fall in, a text serialization ("267/350") and its parser, how several scores are aggregated, and how a score is converted to and from 5-star, 10-point, 100-point and other scales.

This is an EIP-style document. It has a placeholder number (`0`), it has not been submitted to the EIP process, and it is not under the CC0 waiver that EIPs use. See the Copyright section.

## Motivation

*This section is non-normative.*

The usual rating scales have 3, 5, 10 or 100 points. Each one pushes a rater into a few fixed categories. C3L has 350 points. It was first described in "The 350-Star Rating System" (wptk.org/350.html), and this document is the precise version of that page: what counts as a score, how to write one down, and how to turn one into the scales that everyone else uses.

### Why 350 points

The original proposal gives four reasons:

- *Psychological effect.* An unusual number breaks the habits that come with familiar scales, so the rater has to think about the rating.
- *Enhanced granularity.* With 350 discrete points a rater can express small differences. Or just be difficult.
- *Comparative depth.* Closely rated items can be told apart, which reduces clustering.
- *Entertainment value.* Somebody has to explain the difference between a 78-star rating and a 103-star rating.

### The name

350 in Roman numerals is CCCL: three Cs and an L. "C3L" is short for that. The scale is also called the 350-star rating system.

### Disclaimer

The original proposal closes by describing itself as having "absolutely no backing for it" and "no academic standing outside of unrelated degrees", from "someone who likes books but hates stars". This document keeps that standing. It is exact about the arithmetic and makes no claim that 350 points measure anything better than 5 do.

## Specification

### Terminology

A *C3L score* (or just *score*) is an integer from 1 to 350, both inclusive. The section [Valid scores](#valid-scores) states the requirements.

A *band* is one of the five named ranges of scores defined in [Bands](#bands).

A *rater* is the person or program that assigns a score to something.

A *reference scale* is any other rating scale that runs from 0 to a maximum greater than 0. The maximum is called M, and a value on the scale is called S. The 5-star scale is a reference scale with a maximum of 5. A value on a reference scale is not a C3L score: it can be 0 and it can have decimals.

To *round* a number x is to take the largest integer that is less than or equal to x + 0.5. Exact halves go up: 262.5 rounds to [263](#check "round_half_up('262.5')"), and 2.5 rounds to [3](#check "round_half_up('2.5')"). Every use of "round" in this document has this meaning.

> **Note:** Many programming languages round exact halves to the nearest even integer by default, which turns 262.5 into 262. That is not rounding as defined here.

The terms string, code point, ASCII digit and list are used as defined in the WHATWG Infra Standard. The key words MUST, MUST NOT, SHOULD and MAY in the normative sections of this document are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals. Sections marked non-normative, notes and examples contain no requirements.

### Scores and bands

#### Valid scores

A C3L score MUST be an integer. It MUST NOT be less than 1 and MUST NOT be greater than 350.

0 is not a score. There is no way to give something no stars.

A score MUST NOT have a fractional part. Any calculation defined in this document that produces a score, including aggregation ([Aggregation](#aggregation)) and conversion from a reference scale ([From a reference scale](#from-a-reference-scale)), rounds its result to an integer.

#### Bands

Each score falls in exactly one of five bands. Each band covers 70 scores.

*The five bands*

| Number | Band | Lowest score | Highest score | Description (non-normative) |
| --- | --- | --- | --- | --- |
| 1 | Poor | [1](#check "band_range('Poor')[0]") | [70](#check "band_range('Poor')[1]") | Significant flaws, low satisfaction, font hurt brain, possibly made you question life choices. |
| 2 | Fair | [71](#check "band_range('Fair')[0]") | [140](#check "band_range('Fair')[1]") | Below average, full of errors, yet still weirdly charming, like a movie so bad it's good. |
| 3 | Average | [141](#check "band_range('Average')[0]") | [210](#check "band_range('Average')[1]") | Meets basic expectations, neutral satisfaction, the oatmeal of ratings: filling but forgettable. |
| 4 | Good | [211](#check "band_range('Good')[0]") | [280](#check "band_range('Good')[1]") | Exceeds expectations, genuinely enjoyable, would probably recommend but might not remember it exists. |
| 5 | Excellent | [281](#check "band_range('Excellent')[0]") | [350](#check "band_range('Excellent')[1]") | Superior quality, outstanding performance, made you feel like you discovered gravity or invented your own complex rating system. |

The band names and their ranges are normative. The descriptions come from the original proposal and are guidance for raters only.

#### Finding the band

To *find the band* of a score W:

1. Let n be W ÷ 70, rounded up to the nearest integer.
2. Return the band whose number in the band table is n.

**Example.**

70 ÷ 70 is exactly 1, so 70 is [Poor](#check "band(70)"). 71 ÷ 70 is a little more than 1 and goes up to 2, so 71 is [Fair](#check "band(71)"). In the same way 140 is [Fair](#check "band(140)") and 141 is [Average](#check "band(141)"), 210 is [Average](#check "band(210)") and 211 is [Good](#check "band(211)"), and 280 is [Good](#check "band(280)") and 281 is [Excellent](#check "band(281)").

### Entering a score

#### Input methods

A rater can enter a score in three ways:

**Number input.** The rater types the score as a number.

**Slider.** The rater drags a control along a track that runs from 1 to 350.

**Incremental selector.** The rater moves the score up or down in fixed steps, for example with plus and minus buttons.

Whichever method is used, the value that an input control hands on MUST be a C3L score as defined in [Valid scores](#valid-scores). In particular:

- A number input MUST NOT accept 0, a number greater than 350, a negative number, or a number with a fractional part. It MUST NOT quietly change such an entry into a valid score; the rater has to correct it.
- A slider MUST have a lowest position of 1, a highest position of 350, and a step of 1.
- An incremental selector MUST move in whole-number steps, MUST NOT go below 1 and MUST NOT go above 350.

An input control SHOULD show the band of the current score, and MAY show the five bands as labeled segments of the track.

#### The quiz

*This section is non-normative.*

The original proposal offers five questions to help a rater settle on a score:

1. *Story development.* Did the plot unfold gracefully or trip over itself?
2. *Character depth.* Were they cardboard cutouts or oddly relatable human beings?
3. *Pacing.* Was it a sprint, a marathon, or a belly-crawl over glass?
4. *Originality.* Did this break new ground, or was it a pile of tropes?
5. *Overall enjoyment.* Would you repeat it voluntarily or under duress?

The questions have no point weights, and no calculation turns the answers into a score. They are there to make the rater think. The score is still whatever the rater says it is.

### Serialization

A C3L score is written as text in the form `267/350`: the score, a slash, and 350.

#### Serializing

To *serialize a C3L score* W:

1. Let digits be W in base ten, using ASCII digits, with no leading zeros, no sign and no decimal point.
2. Return the concatenation of digits, U+002F (/), and `350`.

A program that writes C3L scores as text MUST produce exactly this output. It MUST NOT add spaces, pad the number with zeros, or use any denominator other than 350.

#### Parsing

To *parse a C3L score* from a string input:

1. If input does not contain exactly one U+002F (/) code point, return failure.
2. Let numerator be the part of input before the U+002F (/), and let denominator be the part after it.
3. If denominator is not exactly `350`, return failure.
4. If numerator is the empty string, or contains a code point that is not an ASCII digit, return failure.
5. If the first code point of numerator is U+0030 (0), return failure.
6. If numerator is more than three code points long, return failure.
7. Let value be numerator interpreted as a base-ten integer.
8. If value is greater than 350, return failure.
9. Return value.

A parser MUST return failure for every string that this algorithm fails on. It MUST NOT trim whitespace, accept other digits, or repair the input in any other way.

> **Note:** The check for a leading U+0030 (0) rejects both `0/350` and numbers with leading zeros such as `0267/350`. Because the denominator has to match `350` exactly, `267/5`, `267/0350` and `267/350.0` all fail.

**Example.**

*Parsing examples*

| Input | Result | Why |
| --- | --- | --- |
| `267/350` | [267](#check "parse('267/350')") |  |
| `1/350` | [1](#check "parse('1/350')") |  |
| `350/350` | [350](#check "parse('350/350')") |  |
| `0/350` | [failure](#check "parse_result('0/350')") | 0 is not a score |
| `0267/350` | [failure](#check "parse_result('0267/350')") | Leading zero |
| `351/350` | [failure](#check "parse_result('351/350')") | Greater than 350 |
| `267/100` | [failure](#check "parse_result('267/100')") | Denominator is not 350 |
| `267` | [failure](#check "parse_result('267')") | No slash |
| `267 / 350` | [failure](#check "parse_result('267 / 350')") | Spaces |
| `267.0/350` | [failure](#check "parse_result('267.0/350')") | Decimal point |

#### Grammar

*This section is non-normative.*

The grammar below, in the ABNF of RFC 5234, describes the same strings as the parsing algorithm. It matches exactly the [350](#check "MAX_SCORE") strings from `1/350` to `350/350`, and no other string. It uses only numeric character values, so letter case plays no part. DIGIT is the core rule of RFC 5234 appendix B.1: `%x30-39`.

```abnf
; C3L serialization, RFC 5234 ABNF. DIGIT is the core rule of RFC 5234 appendix B.1.
; Matches exactly the 350 strings "1/350" through "350/350".

c3l-string   = score "/" denominator

denominator  = %x33.35.30                     ; "350"

score        = one-digit / two-digit / low-hundreds / mid-hundreds / top-score

one-digit    = nonzero-digit                  ; 1 to 9
two-digit    = nonzero-digit DIGIT            ; 10 to 99
low-hundreds = %x31-32 DIGIT DIGIT            ; 100 to 299
mid-hundreds = %x33 %x30-34 DIGIT             ; 300 to 349
top-score    = %x33.35.30                     ; 350

nonzero-digit = %x31-39
```

If the grammar and the algorithm ever disagree, the algorithm is the definition. A standalone copy of the grammar is `grammar/c3l.abnf` in the repository, and a test checks that it is identical to the block above.

### Aggregation

Several scores for the same thing are combined into one by taking their mean.

To *aggregate* a list of scores:

1. If the list is empty, return failure.
2. Let sum be the sum of the items in the list.
3. Let count be the number of items in the list.
4. Return sum ÷ count, rounded.

The result of this algorithm is a C3L score. A program MUST NOT present an aggregate as a C3L score with a fractional part: there is no `273.5/350`.

The mean MUST be rounded once, after the division. A program SHOULD aggregate the original scores, because an aggregate of aggregates can differ from the aggregate of the scores behind them.

**Example.**

The mean of 267 and 280 is 273.5, which lands exactly on a half and goes up: the aggregate is [274](#check "aggregate([267, 280])").

The mean of 70 and 71 is 70.5, so the aggregate is [71](#check "aggregate([70, 71])"). One [Poor](#check "band(70)") score and one [Fair](#check "band(71)") score aggregate to [Fair](#check "band(aggregate([70, 71]))").

The mean of 267, 300 and 141 is exactly [236](#check "aggregate([267, 300, 141])").

### Conversion

#### To a reference scale

To *convert to a reference scale* a score W, given the scale's maximum M:

1. If M is not greater than 0, return failure.
2. Return W × M ÷ 350.

The result is a value on the reference scale, not a C3L score, so it can have decimals. The algorithm itself does not round. A program that shows the result with a fixed number of decimals MUST round at the last decimal shown, with exact halves going up.

> **Note:** W ÷ 350 is the score normalized to the range 0 to 1. The original proposal calls it p.

#### From a reference scale

To *convert from a reference scale* a value S, given the scale's maximum M:

1. If M is not greater than 0, return failure.
2. If S is less than 0 or greater than M, return failure.
3. Let W be 350 × (S ÷ M), rounded.
4. If W is less than 1, set W to 1.
5. Return W.

The result is always a C3L score. The floor of 1 in step 4 exists because a reference scale can hold 0 and C3L cannot.

**Example.**

7.5 on a 10-point scale is 350 × 0.75 = 262.5, which goes up to [263](#check "from_scale('7.5', 10)").

0 stars on a 5-star scale is 350 × 0 = 0, which is raised to [1](#check "from_scale(0, 5)").

#### Common reference scales

The table below applies the two algorithms above to six common scales. The last column converts a score of 267 and shows two decimals.

*Common reference scales*

| Scale | M | From C3L | To C3L, before rounding | 267 is |
| --- | --- | --- | --- | --- |
| 5-star | 5 | W ÷ 70 | 70 × S | [3.81](#check "to_fixed(to_scale(267, 5), 2)") |
| 10-point (IMDb-style) | 10 | W ÷ 35 | 35 × S | [7.63](#check "to_fixed(to_scale(267, 10), 2)") |
| 100-point (Metacritic-style) | 100 | W ÷ 3.5 | 3.5 × S | [76.29](#check "to_fixed(to_scale(267, 100), 2)") |
| Percentage | 100 | W ÷ 3.5, with a percent sign | 3.5 × S | [76.29](#check "to_fixed(to_scale(267, 100), 2)")% |
| 4.0 scale (GPA-style) | 4 | W ÷ 87.5 | 87.5 × S | [3.05](#check "to_fixed(to_scale(267, 4), 2)") |
| 3-star | 3 | 3 × W ÷ 350 | 350 × S ÷ 3 | [2.29](#check "to_fixed(to_scale(267, 3), 2)") |

### Rounded variants

Most sites that show stars show them in fixed steps. This section defines four common displays. Each takes a score W and returns a value on a reference scale.

#### 5-star with half-stars

To find the *half-star value* of a score W:

1. Let stars be W ÷ 70.
2. Return (stars × 2, rounded) ÷ 2.

The result is one of 0, 0.5, 1.0 and so on up to 5.0.

> **Note:** Scores from 1 to [17](#check "max(w for w in range(1, 351) if half_stars(w) == 0)") have a half-star value of 0. That 0 is a value on the 5-star scale. It is not a C3L score, and converting it back gives [1](#check "from_scale(0, 5)").

#### 5-star with quarter-stars

This is the StoryGraph-style display: steps of 0.25, a lowest value of 0.25 and a highest value of 5.00.

To find the *quarter-star value* of a score W:

1. Let stars be W ÷ 70.
2. Let quarters be (stars × 4, rounded) ÷ 4.
3. If quarters is less than 0.25, set quarters to 0.25.
4. If quarters is greater than 5.00, set quarters to 5.00.
5. Return quarters.

> **Note:** The clamp in step 3 only changes the result for scores from [1](#check "min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)") to [8](#check "max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)"), which would otherwise come out as 0.00. A score of 9 already reaches [0.25](#check "to_fixed(quarter_stars(9), 2)") by rounding. The clamp in step 4 never changes the result, because the highest score, 350, is exactly [5.00](#check "to_fixed(quarter_stars(350), 2)").

> **Note:** Converting a quarter-star value back with the conversion from a reference scale does not always give a score in the starting band. Of the 350 scores, [32](#check "len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])") come back one band lower: [71](#check "min(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))") to [78](#check "max(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))"), [141](#check "min(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))") to [148](#check "max(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))"), [211](#check "min(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))") to [218](#check "max(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))") and [281](#check "min(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))") to [288](#check "max(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))"). These are the first eight scores of the Fair, Average, Good and Excellent bands. No score comes back in a higher band, and none moves by more than one band. A program that needs the band has to keep the score itself, not a rounded display of it.

#### 10-point with one decimal

To find the *one-decimal 10-point value* of a score W:

1. Let points be W ÷ 35.
2. Return (points × 10, rounded) ÷ 10.

#### 100-point integer

To find the *integer 100-point value* of a score W:

1. Let points be W ÷ 3.5.
2. Return points, rounded.

> **Note:** For an integer W, none of the four variants in this section ever has to round an exact half. The rule that halves go up only decides results in [Aggregation](#aggregation) and [From a reference scale](#from-a-reference-scale).

### Conformance classes

This document defines requirements for four kinds of thing.

**Conforming C3L score.** A value that meets the requirements of [Valid scores](#valid-scores).

**Conforming C3L string.** A string for which the algorithm to parse a C3L score does not return failure.

**Conforming C3L producer.** A program that writes scores as text. Everything it writes as a score MUST be a conforming C3L string, produced as described in [Serializing](#serializing). If it offers input controls, they MUST meet the requirements of [Input methods](#input-methods).

**Conforming C3L processor.** A program that reads, combines or converts scores. It MUST parse as described in [Parsing](#parsing), aggregate as described in [Aggregation](#aggregation), and convert as described in [Conversion](#conversion) and [Rounded variants](#rounded-variants), for each of those operations that it supports. It MUST round as defined in [Terminology](#terminology) wherever those sections say "rounded".

A program MAY implement the algorithms in this document in any way, as long as the results are the same as the results of the algorithms as written.

A reference implementation in Python, with tests for every example in this document, is in the WPTK/C3L repository on GitHub.

## Rationale

The design choices that need a reason are these.

- Halves go up. Many programming languages round exact halves to the nearest even integer, which turns 262.5 into 262. This document rounds 262.5 to [263](#check "round_half_up('262.5')"), and every algorithm that rounds uses that one rule.
- 0 is not a score, and a value of 0 on another scale converts to [1](#check "from_scale(0, 100)"), so that every C3L score is at least 1.
- The parser accepts exactly the strings of the grammar and repairs nothing, so one score has one text form: `{{serialize(267)}}`.
- A rounded display loses information. A quarter-star round trip lowers the band for [32](#check "len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])") of the 350 scores, so a program that needs the band keeps the score itself.

## Backwards Compatibility

C3L is a new scale and does not change an existing one, so there is nothing to be compatible with. A value from another scale enters C3L through the conversion from a reference scale, and does not always come back unchanged; see the worked examples under Test Cases.

## Test Cases

*This section is non-normative.*

### A score of 267

Take a score of 267.

- It is a valid score: an integer from 1 to 350.
- 267 ÷ 70 is about 3.81, which goes up to 4, so its band is number 4, [Good](#check "band(267)") ([211](#check "band_range('Good')[0]") to [280](#check "band_range('Good')[1]")).
- It serializes as `{{serialize(267)}}`.

On the common reference scales, to two decimals:

- 5-star: 267 ÷ 70 = [3.81](#check "to_fixed(to_scale(267, 5), 2)")
- 10-point: 267 ÷ 35 = [7.63](#check "to_fixed(to_scale(267, 10), 2)")
- 100-point: 267 ÷ 3.5 = [76.29](#check "to_fixed(to_scale(267, 100), 2)")
- Percentage: [76.29](#check "to_fixed(to_scale(267, 100), 2)")%
- 4.0 scale: 267 ÷ 87.5 = [3.05](#check "to_fixed(to_scale(267, 4), 2)")
- 3-star: 3 × 267 ÷ 350 = [2.29](#check "to_fixed(to_scale(267, 3), 2)")

The rounded variants:

- Raw 5-star value: 267 ÷ 70 ≈ [3.8143](#check "to_fixed(to_scale(267, 5), 4)")
- Half-stars: 2 × the raw value ≈ [7.6286](#check "to_fixed(to_scale(267, 5) * 2, 4)"), which rounds to [8](#check "round_half_up(to_scale(267, 5) * 2)"), and 8 ÷ 2 = [4.0](#check "to_fixed(half_stars(267), 1)")
- Quarter-stars: 4 × the raw value ≈ [15.2571](#check "to_fixed(to_scale(267, 5) * 4, 4)"), which rounds to [15](#check "round_half_up(to_scale(267, 5) * 4)"), and 15 ÷ 4 = [3.75](#check "to_fixed(quarter_stars(267), 2)")
- 10-point with one decimal: 267 ÷ 35 ≈ [7.6286](#check "to_fixed(to_scale(267, 10), 4)"), shown as [7.6](#check "to_fixed(ten_point(267), 1)")
- 100-point integer: 267 ÷ 3.5 ≈ [76.2857](#check "to_fixed(to_scale(267, 100), 4)"), shown as [76](#check "hundred_point(267)")

### Coming back from another scale

Rounded displays lose information, so a round trip does not always return the starting score.

- 7.5 out of 10 converts to 350 × 0.75 = 262.5, which is [263](#check "from_scale('7.5', 10)").
- 267 shows as [3.75](#check "to_fixed(quarter_stars(267), 2)") quarter-stars. Converting 3.75 stars back gives 350 × 0.75 = 262.5, which is [263](#check "from_scale(quarter_stars(267), 5)"), not 267. Both are [Good](#check "band(from_scale(quarter_stars(267), 5))").
- 71 is [Fair](#check "band(71)") and shows as [1.00](#check "to_fixed(quarter_stars(71), 2)") quarter-stars. Converting 1 star back gives [70](#check "from_scale(quarter_stars(71), 5)"), which is [Poor](#check "band(from_scale(quarter_stars(71), 5))"). A quarter-star round trip lowers the band for [32](#check "len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])") of the 350 scores; see [5-star with quarter-stars](#5-star-with-quarter-stars).
- 267 shows as [4.0](#check "to_fixed(half_stars(267), 1)") half-stars. Converting 4 stars back gives [280](#check "from_scale(half_stars(267), 5)").
- 267 shows as [76](#check "hundred_point(267)") out of 100. Converting 76 back gives [266](#check "from_scale(hundred_point(267), 100)").

### The bottom of the scale

- A score of 5 is 5 ÷ 70 ≈ [0.0714](#check "to_fixed(to_scale(5, 5), 4)") stars. Rounded to quarter-stars that is 0.00, and the clamp raises it to [0.25](#check "to_fixed(quarter_stars(5), 2)"). The same happens for every score from 1 to 8.
- Converting 0.25 stars back gives 350 × 0.05 = 17.5, which is [18](#check "from_scale('0.25', 5)").
- Converting 0 on any reference scale gives [1](#check "from_scale(0, 100)"), never 0.

### Aggregates on a half

- 267 and 280: mean 273.5, aggregate [274](#check "aggregate([267, 280])").
- 1 and 2: mean 1.5, aggregate [2](#check "aggregate([1, 2])").
- 262 and 263: mean 262.5, aggregate [263](#check "aggregate([262, 263])").
- 1 and 350: mean 175.5, aggregate [176](#check "aggregate([1, 350])").

The file `vectors/c3l-vectors.json` in the repository holds language-neutral test cases for every operation in this document, generated from the reference implementation.

## Reference Implementation

The reference implementation is the Python package in `src/c3l/__init__.py` of the WPTK/C3L repository on GitHub. All arithmetic in it is exact, and it has tests for every example in this document.

## Security Considerations

- A parser that trims whitespace, accepts other digits or repairs its input can give two texts the same score, which matters where a score is compared as text or signed. The parsing algorithm returns failure for all of these.
- The numerator of a score has at most three digits, so a parser needs no arbitrary-length integer and cannot be made to allocate by a long input.
- Floating-point arithmetic can turn an exact half into a value just below it. A program should use exact arithmetic for conversion and aggregation.
- A displayed star value is not the score. A program that stores a rounded display and later converts it back can change a score and its band.

## Copyright

EIPs are released under a CC0 waiver. This EIP-style document is not: it is released under the MIT license, whose text follows.

```text
MIT License

Copyright (c) WPTK

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```
