\" C3L specification as a groff ms paper. Build: see README.md.
.nr HY 0
.na
.if t .ds CD \f[CR]
.if n .ds CD \f[R]
.ND ""
.TL
C3L: The 350-Star Rating System
.AU
WPTK
.AB
C3L is a rating scale with 350 points. This document defines the valid scores and the five bands they fall in, a text serialization ("267/350") and its parser, how several scores are aggregated, and how a score is converted to and from 5-star, 10-point, 100-point and other scales.
.AE
.NH 1
Introduction
.LP
\f[I]This section is non-normative.\f[P]
.LP
The usual rating scales have 3, 5, 10 or 100 points. Each one pushes a rater into a few fixed categories. C3L has 350 points. It was first described in "The 350-Star Rating System" (wptk.org/350.html), and this document is the precise version of that page: what counts as a score, how to write one down, and how to turn one into the scales that everyone else uses.
.NH 2
Why 350 points
.LP
The original proposal gives four reasons:
.IP \[bu] 2
\f[I]Psychological effect.\f[P] An unusual number breaks the habits that come with familiar scales, so the rater has to think about the rating.
.IP \[bu] 2
\f[I]Enhanced granularity.\f[P] With 350 discrete points a rater can express small differences. Or just be difficult.
.IP \[bu] 2
\f[I]Comparative depth.\f[P] Closely rated items can be told apart, which reduces clustering.
.IP \[bu] 2
\f[I]Entertainment value.\f[P] Somebody has to explain the difference between a 78-star rating and a 103-star rating.
.LP
.NH 2
The name
.LP
350 in Roman numerals is CCCL: three Cs and an L. "C3L" is short for that. The scale is also called the 350-star rating system.
.NH 2
Disclaimer
.LP
The original proposal closes by describing itself as having "absolutely no backing for it" and "no academic standing outside of unrelated degrees", from "someone who likes books but hates stars". This document keeps that standing. It is exact about the arithmetic and makes no claim that 350 points measure anything better than 5 do.
.NH 1
Terminology
.LP
A \f[I]C3L score\f[P] (or just \f[I]score\f[P]) is an integer from 1 to 350, both inclusive. The section \[lq]Valid scores\[rq] states the requirements.
.LP
A \f[I]band\f[P] is one of the five named ranges of scores defined in \[lq]Bands\[rq].
.LP
A \f[I]rater\f[P] is the person or program that assigns a score to something.
.LP
A \f[I]reference scale\f[P] is any other rating scale that runs from 0 to a maximum greater than 0. The maximum is called M, and a value on the scale is called S. The 5-star scale is a reference scale with a maximum of 5. A value on a reference scale is not a C3L score: it can be 0 and it can have decimals.
.LP
To \f[I]round\f[P] a number x is to take the largest integer that is less than or equal to x + 0.5. Exact halves go up: 262.5 rounds to \c
263\c\"CHK round_half_up('262.5')
, and 2.5 rounds to \c
3\c\"CHK round_half_up('2.5')
\&. Every use of "round" in this document has this meaning.
.LP
\f[B]Note:\f[P] Many programming languages round exact halves to the nearest even integer by default, which turns 262.5 into 262. That is not rounding as defined here.
.LP
The terms string, code point, ASCII digit and list are used as defined in the WHATWG Infra Standard. The key words MUST, MUST NOT, SHOULD and MAY in the normative sections of this document are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals. Sections marked non-normative, notes and examples contain no requirements.
.NH 1
Scores and bands
.NH 2
Valid scores
.LP
A C3L score MUST be an integer. It MUST NOT be less than 1 and MUST NOT be greater than 350.
.LP
0 is not a score. There is no way to give something no stars.
.LP
A score MUST NOT have a fractional part. Any calculation defined in this document that produces a score, including aggregation (\[lq]Aggregation\[rq]) and conversion from a reference scale (\[lq]From a reference scale\[rq]), rounds its result to an integer.
.NH 2
Bands
.LP
Each score falls in exactly one of five bands. Each band covers 70 scores.
.LP
\f[B]The five bands\f[P]
.TS
allbox tab(|);
lw(0.7i) lw(0.95i) lw(0.7i) lw(0.7i) lw(1.5i).
T{
\f[B]Number\f[P]
T}|T{
\f[B]Band\f[P]
T}|T{
\f[B]Lowest score\f[P]
T}|T{
\f[B]Highest score\f[P]
T}|T{
\f[B]Description (non-normative)\f[P]
T}
T{
1
T}|T{
Poor
T}|T{
1\"CHK band_range('Poor')[0]
T}|T{
70\"CHK band_range('Poor')[1]
T}|T{
Significant flaws, low satisfaction, font hurt brain, possibly made you question life choices.
T}
T{
2
T}|T{
Fair
T}|T{
71\"CHK band_range('Fair')[0]
T}|T{
140\"CHK band_range('Fair')[1]
T}|T{
Below average, full of errors, yet still weirdly charming, like a movie so bad it's good.
T}
T{
3
T}|T{
Average
T}|T{
141\"CHK band_range('Average')[0]
T}|T{
210\"CHK band_range('Average')[1]
T}|T{
Meets basic expectations, neutral satisfaction, the oatmeal of ratings: filling but forgettable.
T}
T{
4
T}|T{
Good
T}|T{
211\"CHK band_range('Good')[0]
T}|T{
280\"CHK band_range('Good')[1]
T}|T{
Exceeds expectations, genuinely enjoyable, would probably recommend but might not remember it exists.
T}
T{
5
T}|T{
Excellent
T}|T{
281\"CHK band_range('Excellent')[0]
T}|T{
350\"CHK band_range('Excellent')[1]
T}|T{
Superior quality, outstanding performance, made you feel like you discovered gravity or invented your own complex rating system.
T}
.TE
.LP
.LP
The band names and their ranges are normative. The descriptions come from the original proposal and are guidance for raters only.
.NH 2
Finding the band
.LP
To \f[I]find the band\f[P] of a score W:
.IP 1. 3
Let n be W \[di] 70, rounded up to the nearest integer.
.IP 2. 3
Return the band whose number in the band table is n.
.LP
.LP
\f[I]Example.\f[P]
.RS
.LP
70 \[di] 70 is exactly 1, so 70 is \c
Poor\c\"CHK band(70)
\&. 71 \[di] 70 is a little more than 1 and goes up to 2, so 71 is \c
Fair\c\"CHK band(71)
\&. In the same way 140 is \c
Fair \c\"CHK band(140)
and 141 is \c
Average\c\"CHK band(141)
, 210 is \c
Average \c\"CHK band(210)
and 211 is \c
Good\c\"CHK band(211)
, and 280 is \c
Good \c\"CHK band(280)
and 281 is \c
Excellent\c\"CHK band(281)
\&.
.RE
.NH 1
Entering a score
.NH 2
Input methods
.LP
A rater can enter a score in three ways:
.IP "\f[B]Number input\f[P]" 2.4i
The rater types the score as a number.
.IP "\f[B]Slider\f[P]" 2.4i
The rater drags a control along a track that runs from 1 to 350.
.IP "\f[B]Incremental selector\f[P]" 2.4i
The rater moves the score up or down in fixed steps, for example with plus and minus buttons.
.LP
.LP
Whichever method is used, the value that an input control hands on MUST be a C3L score as defined in \[lq]Valid scores\[rq]. In particular:
.IP \[bu] 2
A number input MUST NOT accept 0, a number greater than 350, a negative number, or a number with a fractional part. It MUST NOT quietly change such an entry into a valid score; the rater has to correct it.
.IP \[bu] 2
A slider MUST have a lowest position of 1, a highest position of 350, and a step of 1.
.IP \[bu] 2
An incremental selector MUST move in whole-number steps, MUST NOT go below 1 and MUST NOT go above 350.
.LP
.LP
An input control SHOULD show the band of the current score, and MAY show the five bands as labeled segments of the track.
.NH 2
The quiz
.LP
\f[I]This section is non-normative.\f[P]
.LP
The original proposal offers five questions to help a rater settle on a score:
.IP 1. 3
\f[I]Story development.\f[P] Did the plot unfold gracefully or trip over itself?
.IP 2. 3
\f[I]Character depth.\f[P] Were they cardboard cutouts or oddly relatable human beings?
.IP 3. 3
\f[I]Pacing.\f[P] Was it a sprint, a marathon, or a belly-crawl over glass?
.IP 4. 3
\f[I]Originality.\f[P] Did this break new ground, or was it a pile of tropes?
.IP 5. 3
\f[I]Overall enjoyment.\f[P] Would you repeat it voluntarily or under duress?
.LP
.LP
The questions have no point weights, and no calculation turns the answers into a score. They are there to make the rater think. The score is still whatever the rater says it is.
.NH 1
Serialization
.LP
A C3L score is written as text in the form \*[CD]267/350\f[P]: the score, a slash, and 350.
.NH 2
Serializing
.LP
To \f[I]serialize a C3L score\f[P] W:
.IP 1. 3
Let digits be W in base ten, using ASCII digits, with no leading zeros, no sign and no decimal point.
.IP 2. 3
Return the concatenation of digits, U+002F (/), and \*[CD]350\f[P].
.LP
.LP
A program that writes C3L scores as text MUST produce exactly this output. It MUST NOT add spaces, pad the number with zeros, or use any denominator other than 350.
.NH 2
Parsing
.LP
To \f[I]parse a C3L score\f[P] from a string input:
.IP 1. 3
If input does not contain exactly one U+002F (/) code point, return failure.
.IP 2. 3
Let numerator be the part of input before the U+002F (/), and let denominator be the part after it.
.IP 3. 3
If denominator is not exactly \*[CD]350\f[P], return failure.
.IP 4. 3
If numerator is the empty string, or contains a code point that is not an ASCII digit, return failure.
.IP 5. 3
If the first code point of numerator is U+0030 (0), return failure.
.IP 6. 3
If numerator is more than three code points long, return failure.
.IP 7. 3
Let value be numerator interpreted as a base-ten integer.
.IP 8. 3
If value is greater than 350, return failure.
.IP 9. 3
Return value.
.LP
.LP
A parser MUST return failure for every string that this algorithm fails on. It MUST NOT trim whitespace, accept other digits, or repair the input in any other way.
.LP
\f[B]Note:\f[P] The check for a leading U+0030 (0) rejects both \*[CD]0/350\f[P] and numbers with leading zeros such as \*[CD]0267/350\f[P]. Because the denominator has to match \*[CD]350\f[P] exactly, \*[CD]267/5\f[P], \*[CD]267/0350\f[P] and \*[CD]267/350.0\f[P] all fail.
.LP
\f[I]Example.\f[P]
.RS
.LP
\f[B]Parsing examples\f[P]
.TS
allbox tab(|);
lw(1.6i) lw(1.0i) lw(2.0i).
T{
\f[B]Input\f[P]
T}|T{
\f[B]Result\f[P]
T}|T{
\f[B]Why\f[P]
T}
T{
\*[CD]267/350\f[P]
T}|T{
267\"CHK parse('267/350')
T}|T{

T}
T{
\*[CD]1/350\f[P]
T}|T{
1\"CHK parse('1/350')
T}|T{

T}
T{
\*[CD]350/350\f[P]
T}|T{
350\"CHK parse('350/350')
T}|T{

T}
T{
\*[CD]0/350\f[P]
T}|T{
failure\"CHK parse_result('0/350')
T}|T{
0 is not a score
T}
T{
\*[CD]0267/350\f[P]
T}|T{
failure\"CHK parse_result('0267/350')
T}|T{
Leading zero
T}
T{
\*[CD]351/350\f[P]
T}|T{
failure\"CHK parse_result('351/350')
T}|T{
Greater than 350
T}
T{
\*[CD]267/100\f[P]
T}|T{
failure\"CHK parse_result('267/100')
T}|T{
Denominator is not 350
T}
T{
\*[CD]267\f[P]
T}|T{
failure\"CHK parse_result('267')
T}|T{
No slash
T}
T{
\*[CD]267 / 350\f[P]
T}|T{
failure\"CHK parse_result('267 / 350')
T}|T{
Spaces
T}
T{
\*[CD]267.0/350\f[P]
T}|T{
failure\"CHK parse_result('267.0/350')
T}|T{
Decimal point
T}
.TE
.LP
.RE
.NH 2
Grammar
.LP
\f[I]This section is non-normative.\f[P]
.LP
The grammar below, in the ABNF of RFC 5234, describes the same strings as the parsing algorithm. It matches exactly the \c
350 \c\"CHK MAX_SCORE
strings from \*[CD]1/350\f[P] to \*[CD]350/350\f[P], and no other string. It uses only numeric character values, so letter case plays no part. DIGIT is the core rule of RFC 5234 appendix B.1: \*[CD]%x30-39\f[P].
.DS L
.if t .ft CR
.nf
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
.fi
.if t .ft P
.DE
.LP
If the grammar and the algorithm ever disagree, the algorithm is the definition. A standalone copy of the grammar is \*[CD]grammar/c3l.abnf\f[P] in the repository, and a test checks that it is identical to the block above.
.NH 1
Aggregation
.LP
Several scores for the same thing are combined into one by taking their mean.
.LP
To \f[I]aggregate\f[P] a list of scores:
.IP 1. 3
If the list is empty, return failure.
.IP 2. 3
Let sum be the sum of the items in the list.
.IP 3. 3
Let count be the number of items in the list.
.IP 4. 3
Return sum \[di] count, rounded.
.LP
.LP
The result of this algorithm is a C3L score. A program MUST NOT present an aggregate as a C3L score with a fractional part: there is no \*[CD]273.5/350\f[P].
.LP
The mean MUST be rounded once, after the division. A program SHOULD aggregate the original scores, because an aggregate of aggregates can differ from the aggregate of the scores behind them.
.LP
\f[I]Example.\f[P]
.RS
.LP
The mean of 267 and 280 is 273.5, which lands exactly on a half and goes up: the aggregate is \c
274\c\"CHK aggregate([267, 280])
\&.
.LP
The mean of 70 and 71 is 70.5, so the aggregate is \c
71\c\"CHK aggregate([70, 71])
\&. One \c
Poor \c\"CHK band(70)
score and one \c
Fair \c\"CHK band(71)
score aggregate to \c
Fair\c\"CHK band(aggregate([70, 71]))
\&.
.LP
The mean of 267, 300 and 141 is exactly \c
236\c\"CHK aggregate([267, 300, 141])
\&.
.RE
.NH 1
Conversion
.NH 2
To a reference scale
.LP
To \f[I]convert to a reference scale\f[P] a score W, given the scale's maximum M:
.IP 1. 3
If M is not greater than 0, return failure.
.IP 2. 3
Return W \[mu] M \[di] 350.
.LP
.LP
The result is a value on the reference scale, not a C3L score, so it can have decimals. The algorithm itself does not round. A program that shows the result with a fixed number of decimals MUST round at the last decimal shown, with exact halves going up.
.LP
\f[B]Note:\f[P] W \[di] 350 is the score normalized to the range 0 to 1. The original proposal calls it p.
.NH 2
From a reference scale
.LP
To \f[I]convert from a reference scale\f[P] a value S, given the scale's maximum M:
.IP 1. 3
If M is not greater than 0, return failure.
.IP 2. 3
If S is less than 0 or greater than M, return failure.
.IP 3. 3
Let W be 350 \[mu] (S \[di] M), rounded.
.IP 4. 3
If W is less than 1, set W to 1.
.IP 5. 3
Return W.
.LP
.LP
The result is always a C3L score. The floor of 1 in step 4 exists because a reference scale can hold 0 and C3L cannot.
.LP
\f[I]Example.\f[P]
.RS
.LP
7.5 on a 10-point scale is 350 \[mu] 0.75 = 262.5, which goes up to \c
263\c\"CHK from_scale('7.5', 10)
\&.
.LP
0 stars on a 5-star scale is 350 \[mu] 0 = 0, which is raised to \c
1\c\"CHK from_scale(0, 5)
\&.
.RE
.NH 2
Common reference scales
.LP
The table below applies the two algorithms above to six common scales. The last column converts a score of 267 and shows two decimals.
.LP
\f[B]Common reference scales\f[P]
.TS
allbox tab(|);
lw(1.3i) lw(0.35i) lw(0.9i) lw(1.0i) lw(0.7i).
T{
\f[B]Scale\f[P]
T}|T{
\f[B]M\f[P]
T}|T{
\f[B]From C3L\f[P]
T}|T{
\f[B]To C3L, before rounding\f[P]
T}|T{
\f[B]267 is\f[P]
T}
T{
5-star
T}|T{
5
T}|T{
W \[di] 70
T}|T{
70 \[mu] S
T}|T{
3.81\"CHK to_fixed(to_scale(267, 5), 2)
T}
T{
10-point (IMDb-style)
T}|T{
10
T}|T{
W \[di] 35
T}|T{
35 \[mu] S
T}|T{
7.63\"CHK to_fixed(to_scale(267, 10), 2)
T}
T{
100-point (Metacritic-style)
T}|T{
100
T}|T{
W \[di] 3.5
T}|T{
3.5 \[mu] S
T}|T{
76.29\"CHK to_fixed(to_scale(267, 100), 2)
T}
T{
Percentage
T}|T{
100
T}|T{
W \[di] 3.5, with a percent sign
T}|T{
3.5 \[mu] S
T}|T{
76.29\c\"CHK to_fixed(to_scale(267, 100), 2)
%
T}
T{
4.0 scale (GPA-style)
T}|T{
4
T}|T{
W \[di] 87.5
T}|T{
87.5 \[mu] S
T}|T{
3.05\"CHK to_fixed(to_scale(267, 4), 2)
T}
T{
3-star
T}|T{
3
T}|T{
3 \[mu] W \[di] 350
T}|T{
350 \[mu] S \[di] 3
T}|T{
2.29\"CHK to_fixed(to_scale(267, 3), 2)
T}
.TE
.LP
.NH 1
Rounded variants
.LP
Most sites that show stars show them in fixed steps. This section defines four common displays. Each takes a score W and returns a value on a reference scale.
.NH 2
5-star with half-stars
.LP
To find the \f[I]half-star value\f[P] of a score W:
.IP 1. 3
Let stars be W \[di] 70.
.IP 2. 3
Return (stars \[mu] 2, rounded) \[di] 2.
.LP
.LP
The result is one of 0, 0.5, 1.0 and so on up to 5.0.
.LP
\f[B]Note:\f[P] Scores from 1 to \c
17 \c\"CHK max(w for w in range(1, 351) if half_stars(w) == 0)
have a half-star value of 0. That 0 is a value on the 5-star scale. It is not a C3L score, and converting it back gives \c
1\c\"CHK from_scale(0, 5)
\&.
.NH 2
5-star with quarter-stars
.LP
This is the StoryGraph-style display: steps of 0.25, a lowest value of 0.25 and a highest value of 5.00.
.LP
To find the \f[I]quarter-star value\f[P] of a score W:
.IP 1. 3
Let stars be W \[di] 70.
.IP 2. 3
Let quarters be (stars \[mu] 4, rounded) \[di] 4.
.IP 3. 3
If quarters is less than 0.25, set quarters to 0.25.
.IP 4. 3
If quarters is greater than 5.00, set quarters to 5.00.
.IP 5. 3
Return quarters.
.LP
.LP
\f[B]Note:\f[P] The clamp in step 3 only changes the result for scores from \c
1 \c\"CHK min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)
to \c
8\c\"CHK max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)
, which would otherwise come out as 0.00. A score of 9 already reaches \c
0.25 \c\"CHK to_fixed(quarter_stars(9), 2)
by rounding. The clamp in step 4 never changes the result, because the highest score, 350, is exactly \c
5.00\c\"CHK to_fixed(quarter_stars(350), 2)
\&.
.LP
\f[B]Note:\f[P] Converting a quarter-star value back with the conversion from a reference scale does not always give a score in the starting band. Of the 350 scores, \c
32 \c\"CHK len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])
come back one band lower: \c
71 \c\"CHK min(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))
to \c
78\c\"CHK max(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))
, \c
141 \c\"CHK min(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))
to \c
148\c\"CHK max(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))
, \c
211 \c\"CHK min(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))
to \c
218 \c\"CHK max(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))
and \c
281 \c\"CHK min(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))
to \c
288\c\"CHK max(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))
\&. These are the first eight scores of the Fair, Average, Good and Excellent bands. No score comes back in a higher band, and none moves by more than one band. A program that needs the band has to keep the score itself, not a rounded display of it.
.NH 2
10-point with one decimal
.LP
To find the \f[I]one-decimal 10-point value\f[P] of a score W:
.IP 1. 3
Let points be W \[di] 35.
.IP 2. 3
Return (points \[mu] 10, rounded) \[di] 10.
.LP
.NH 2
100-point integer
.LP
To find the \f[I]integer 100-point value\f[P] of a score W:
.IP 1. 3
Let points be W \[di] 3.5.
.IP 2. 3
Return points, rounded.
.LP
.LP
\f[B]Note:\f[P] For an integer W, none of the four variants in this section ever has to round an exact half. The rule that halves go up only decides results in \[lq]Aggregation\[rq] and \[lq]From a reference scale\[rq].
.NH 1
Worked examples
.LP
\f[I]This section is non-normative.\f[P]
.NH 2
A score of 267
.LP
Take a score of 267.
.IP \[bu] 2
It is a valid score: an integer from 1 to 350.
.IP \[bu] 2
267 \[di] 70 is about 3.81, which goes up to 4, so its band is number 4, \c
Good \c\"CHK band(267)
(\c
211 \c\"CHK band_range('Good')[0]
to \c
280\c\"CHK band_range('Good')[1]
).
.IP \[bu] 2
It serializes as \*[CD]{{serialize(267)}}\f[P].
.LP
.LP
On the common reference scales, to two decimals:
.IP \[bu] 2
5-star: 267 \[di] 70 = \c
3.81\"CHK to_fixed(to_scale(267, 5), 2)
.IP \[bu] 2
10-point: 267 \[di] 35 = \c
7.63\"CHK to_fixed(to_scale(267, 10), 2)
.IP \[bu] 2
100-point: 267 \[di] 3.5 = \c
76.29\"CHK to_fixed(to_scale(267, 100), 2)
.IP \[bu] 2
Percentage: \c
76.29\c\"CHK to_fixed(to_scale(267, 100), 2)
%
.IP \[bu] 2
4.0 scale: 267 \[di] 87.5 = \c
3.05\"CHK to_fixed(to_scale(267, 4), 2)
.IP \[bu] 2
3-star: 3 \[mu] 267 \[di] 350 = \c
2.29\"CHK to_fixed(to_scale(267, 3), 2)
.LP
.LP
The rounded variants:
.IP \[bu] 2
Raw 5-star value: 267 \[di] 70 \[~=] \c
3.8143\"CHK to_fixed(to_scale(267, 5), 4)
.IP \[bu] 2
Half-stars: 2 \[mu] the raw value \[~=] \c
7.6286\c\"CHK to_fixed(to_scale(267, 5) * 2, 4)
, which rounds to \c
8\c\"CHK round_half_up(to_scale(267, 5) * 2)
, and 8 \[di] 2 = \c
4.0\"CHK to_fixed(half_stars(267), 1)
.IP \[bu] 2
Quarter-stars: 4 \[mu] the raw value \[~=] \c
15.2571\c\"CHK to_fixed(to_scale(267, 5) * 4, 4)
, which rounds to \c
15\c\"CHK round_half_up(to_scale(267, 5) * 4)
, and 15 \[di] 4 = \c
3.75\"CHK to_fixed(quarter_stars(267), 2)
.IP \[bu] 2
10-point with one decimal: 267 \[di] 35 \[~=] \c
7.6286\c\"CHK to_fixed(to_scale(267, 10), 4)
, shown as \c
7.6\"CHK to_fixed(ten_point(267), 1)
.IP \[bu] 2
100-point integer: 267 \[di] 3.5 \[~=] \c
76.2857\c\"CHK to_fixed(to_scale(267, 100), 4)
, shown as \c
76\"CHK hundred_point(267)
.LP
.NH 2
Coming back from another scale
.LP
Rounded displays lose information, so a round trip does not always return the starting score.
.IP \[bu] 2
7.5 out of 10 converts to 350 \[mu] 0.75 = 262.5, which is \c
263\c\"CHK from_scale('7.5', 10)
\&.
.IP \[bu] 2
267 shows as \c
3.75 \c\"CHK to_fixed(quarter_stars(267), 2)
quarter-stars. Converting 3.75 stars back gives 350 \[mu] 0.75 = 262.5, which is \c
263\c\"CHK from_scale(quarter_stars(267), 5)
, not 267. Both are \c
Good\c\"CHK band(from_scale(quarter_stars(267), 5))
\&.
.IP \[bu] 2
71 is \c
Fair \c\"CHK band(71)
and shows as \c
1.00 \c\"CHK to_fixed(quarter_stars(71), 2)
quarter-stars. Converting 1 star back gives \c
70\c\"CHK from_scale(quarter_stars(71), 5)
, which is \c
Poor\c\"CHK band(from_scale(quarter_stars(71), 5))
\&. A quarter-star round trip lowers the band for \c
32 \c\"CHK len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])
of the 350 scores; see \[lq]5-star with quarter-stars\[rq].
.IP \[bu] 2
267 shows as \c
4.0 \c\"CHK to_fixed(half_stars(267), 1)
half-stars. Converting 4 stars back gives \c
280\c\"CHK from_scale(half_stars(267), 5)
\&.
.IP \[bu] 2
267 shows as \c
76 \c\"CHK hundred_point(267)
out of 100. Converting 76 back gives \c
266\c\"CHK from_scale(hundred_point(267), 100)
\&.
.LP
.NH 2
The bottom of the scale
.IP \[bu] 2
A score of 5 is 5 \[di] 70 \[~=] \c
0.0714 \c\"CHK to_fixed(to_scale(5, 5), 4)
stars. Rounded to quarter-stars that is 0.00, and the clamp raises it to \c
0.25\c\"CHK to_fixed(quarter_stars(5), 2)
\&. The same happens for every score from 1 to 8.
.IP \[bu] 2
Converting 0.25 stars back gives 350 \[mu] 0.05 = 17.5, which is \c
18\c\"CHK from_scale('0.25', 5)
\&.
.IP \[bu] 2
Converting 0 on any reference scale gives \c
1\c\"CHK from_scale(0, 100)
, never 0.
.LP
.NH 2
Aggregates on a half
.IP \[bu] 2
267 and 280: mean 273.5, aggregate \c
274\c\"CHK aggregate([267, 280])
\&.
.IP \[bu] 2
1 and 2: mean 1.5, aggregate \c
2\c\"CHK aggregate([1, 2])
\&.
.IP \[bu] 2
262 and 263: mean 262.5, aggregate \c
263\c\"CHK aggregate([262, 263])
\&.
.IP \[bu] 2
1 and 350: mean 175.5, aggregate \c
176\c\"CHK aggregate([1, 350])
\&.
.LP
.NH 1
Conformance classes
.LP
This document defines requirements for four kinds of thing.
.IP "\f[B]Conforming C3L score\f[P]" 2.4i
A value that meets the requirements of \[lq]Valid scores\[rq].
.IP "\f[B]Conforming C3L string\f[P]" 2.4i
A string for which the algorithm to parse a C3L score does not return failure.
.IP "\f[B]Conforming C3L producer\f[P]" 2.4i
A program that writes scores as text. Everything it writes as a score MUST be a conforming C3L string, produced as described in \[lq]Serializing\[rq]. If it offers input controls, they MUST meet the requirements of \[lq]Input methods\[rq].
.IP "\f[B]Conforming C3L processor\f[P]" 2.4i
A program that reads, combines or converts scores. It MUST parse as described in \[lq]Parsing\[rq], aggregate as described in \[lq]Aggregation\[rq], and convert as described in \[lq]Conversion\[rq] and \[lq]Rounded variants\[rq], for each of those operations that it supports. It MUST round as defined in \[lq]Terminology\[rq] wherever those sections say "rounded".
.LP
.LP
A program MAY implement the algorithms in this document in any way, as long as the results are the same as the results of the algorithms as written.
.LP
A reference implementation in Python, with tests for every example in this document, is in the WPTK/C3L repository on GitHub.
.SH
Copyright
.LP
MIT License
.LP
Copyright (c) WPTK
.LP
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
.LP
The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
.LP
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
