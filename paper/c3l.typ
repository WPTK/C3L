// C3L: the 350-star rating scale. Build: typst compile paper/c3l.typ paper/c3l.pdf
//
// Numbers that come out of a calculation in the static text are wrapped in chk(), which
// takes a Python expression as a string and the shown text as content.
// tests/test_ecmarkup_typst_numbers.py evaluates each expression with the Python
// reference implementation and compares the result with the shown text.
// Numbers in the Results section are read from stats.json, which
// scripts/ratings_stats.py computes from a ratings CSV.

#let chk(expression, body) = body

// Text font. Typst warns about every font family it cannot find, so a fallback list of
// system fonts would warn on every machine. scripts/build_ecmarkup_typst.sh picks the
// first installed sans-serif family and passes it as --input font=NAME. Without that
// input the paper uses Libertinus Serif, which Typst ships inside its own binary.
#let text-font = sys.inputs.at("font", default: "Libertinus Serif")

#let stats = json("stats.json")
#let accent = rgb("#2f3b4a")
#let grey = luma(120)
#let light = luma(225)

#set document(title: "C3L: a 350-point rating scale", author: "WPTK")
#set page(
  paper: "a4",
  margin: (x: 2.4cm, y: 2.6cm),
  numbering: "1",
  footer: context align(center, text(size: 8pt, fill: grey)[#counter(page).display()]),
)
#set text(
  font: (text-font, "Libertinus Serif"),
  size: 10pt,
  lang: "en",
)
#set par(justify: true, leading: 0.62em, spacing: 0.9em)
#set heading(numbering: "1.1")
#show heading: set text(fill: accent)
#show heading: set block(above: 1.4em, below: 0.8em)
#show heading.where(level: 1): set text(size: 12pt)
#show link: set text(fill: accent)
#show raw: set text(font: "DejaVu Sans Mono", size: 8.5pt)

#let sample_notice = if stats.source == "sample" {
  block(
    width: 100%,
    inset: 8pt,
    stroke: 1pt + accent,
    fill: luma(245),
    text(weight: "bold")[These figures come from an invented sample, not real ratings.],
  )
}

#let grid-table(columns, ..cells) = table(
  columns: columns,
  stroke: (x, y) => (
    top: if y == 0 { 0.8pt + accent } else if y == 1 { 0.5pt + accent } else { none },
    bottom: 0.8pt + accent,
  ),
  inset: (x: 5pt, y: 4pt),
  align: left,
  ..cells,
)

#align(center)[
  #text(size: 20pt, weight: "bold", fill: accent)[C3L: a 350-point rating scale]
  #v(0.4em)
  #text(size: 11pt)[WPTK]
]

#v(1em)

#sample_notice

#v(0.6em)

#pad(x: 1cm)[
  #set par(justify: true)
  #text(weight: "bold")[Abstract.]
  C3L is a rating scale with 350 points. A score is an integer from 1 to 350, and the scores fall in five
  bands of 70. This paper states the scale, the one rounding rule that all of its arithmetic uses, the text form
  `267/350`, and how a score converts to and from the 5-star, 10-point and 100-point scales. The Results
  section is computed from a ratings file by a script, and the paper says whether that file is real or an
  invented sample.
]

= Introduction

The usual rating scales have 3, 5, 10 or 100 points, and each one pushes a rater into a few fixed categories.
C3L has 350 points. It was first described on the page "The 350-Star Rating System"
(#link("https://wptk.org/350.html")), and the specification at #link("https://wptk.github.io/C3L/spec/")
makes it precise: what counts as a score, how to write one down, and how to turn one into the scales that
everyone else uses. This paper summarises that specification and shows what the scale looks like on a set of
ratings.

The name comes from the Roman numeral for 350, CCCL: three Cs and an L. The original proposal gives four reasons
for so many points: an unusual number breaks the habits of familiar scales, 350 points express small
differences, closely rated items can be told apart, and somebody has to explain the difference between a
78-star rating and a 103-star rating.

= The scale and bands

A *C3L score* is an integer $W$ with $1 <= W <= 350$. Zero is not a score, and no score has a fractional part.
Every calculation that produces a score rounds its result to an integer, and "round" always means round half
up. The five bands each cover 70 scores.

#figure(
  grid-table(
    (auto, auto, auto, auto, 1fr),
    [*Number*], [*Band*], [*Lowest*], [*Highest*], [*Description*],
    [1], [Poor], [#chk("band_range('Poor')[0]")[1]], [#chk("band_range('Poor')[1]")[70]],
    [Significant flaws, low satisfaction.],
    [2], [Fair], [#chk("band_range('Fair')[0]")[71]], [#chk("band_range('Fair')[1]")[140]],
    [Below average, but weirdly charming.],
    [3], [Average], [#chk("band_range('Average')[0]")[141]], [#chk("band_range('Average')[1]")[210]],
    [Meets basic expectations.],
    [4], [Good], [#chk("band_range('Good')[0]")[211]], [#chk("band_range('Good')[1]")[280]],
    [Exceeds expectations, genuinely enjoyable.],
    [5], [Excellent], [#chk("band_range('Excellent')[0]")[281]], [#chk("band_range('Excellent')[1]")[350]],
    [Superior quality, outstanding performance.],
  ),
  caption: [The five bands of C3L.],
)

The band of a score $W$ is number $n = ceil(W / 70)$. The boundaries fall where the arithmetic says: 70 is
#chk("band(70)")[Poor] because $70 / 70 = 1$ exactly, and 71 is #chk("band(71)")[Fair] because $71 / 70$ is a
little more than 1. In the same way 140 is #chk("band(140)")[Fair], 141 is #chk("band(141)")[Average], 280 is
#chk("band(280)")[Good] and 281 is #chk("band(281)")[Excellent].

A score is written as text in exactly one form, the score, a slash and 350, for example
#text(font: "DejaVu Sans Mono", size: 8.5pt)[#chk("serialize(267)")[267/350]]. A parser rejects a missing slash, spaces, a leading zero, a decimal point, a
score of 0 or more than 350, and any denominator other than 350.

= Conversion and rounding

== Rounding

Round half up takes the largest integer that is less than or equal to $x + 1/2$:
$ "round"(x) = floor(x + 1/2). $
Exact halves go up, so $"round"(262.5)$ is #chk("round_half_up('262.5')")[263] and $"round"(2.5)$ is
#chk("round_half_up('2.5')")[3]. Many programming languages round an exact half to the nearest even integer,
which turns 262.5 into 262; that is not the rule used here.

== To and from another scale

Let $M$ be the maximum of another scale and $S$ a value on it. Converting a score $W$ to that scale needs no
rounding, and converting a value to C3L rounds once and never goes below 1:
$ S = W times M / 350 quad quad W = max(1, "round"(350 times S / M)). $
The floor of 1 exists because other scales can hold 0 and C3L cannot. For example 7.5 on a 10-point scale is
$350 times 0.75 = 262.5$, which goes up to #chk("from_scale('7.5', 10)")[263], and 0 stars is
#chk("from_scale(0, 5)")[1].

#figure(
  grid-table(
    (1fr, auto, auto, auto),
    [*Scale*], [*$M$*], [*From C3L*], [*267 is*],
    [5-star], [5], [$W / 70$], [#chk("to_fixed(to_scale(267, 5), 2)")[3.81]],
    [10-point], [10], [$W / 35$], [#chk("to_fixed(to_scale(267, 10), 2)")[7.63]],
    [100-point], [100], [$W / 3.5$], [#chk("to_fixed(to_scale(267, 100), 2)")[76.29]],
    [4.0 scale], [4], [$W / 87.5$], [#chk("to_fixed(to_scale(267, 4), 2)")[3.05]],
    [3-star], [3], [$3 W / 350$], [#chk("to_fixed(to_scale(267, 3), 2)")[2.29]],
  ),
  caption: [A score of $W = 267$ on common scales, to two decimals.],
)

== Rounded displays

Sites that show stars show them in fixed steps. Four displays are defined, each from a score $W$:

- Half-stars: $display("round"(2 W / 70) / 2)$. For $W = 267$ this is #chk("to_fixed(half_stars(267), 1)")[4.0].
- Quarter-stars, clamped to 0.25 through 5:
  $ Q(W) = min(5, max(1/4, "round"(4 W / 70) / 4)). $
  For $W = 267$ this is #chk("to_fixed(quarter_stars(267), 2)")[3.75]. Scores 1 to
  #chk("max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)")[8] would round to 0.00 and are
  raised to 0.25.
- 10-point with one decimal: $display("round"(10 W / 35) / 10)$, which is #chk("to_fixed(ten_point(267), 1)")[7.6] for 267.
- 100-point integer: $display("round"(W / 3.5))$, which is #chk("hundred_point(267)")[76] for 267.

Rounded displays lose information, so a round trip does not always return the starting score. 267 shows as
#chk("to_fixed(quarter_stars(267), 2)")[3.75] quarter-stars, and 3.75 stars converts back to
#chk("from_scale(quarter_stars(267), 5)")[263], not 267, although both are
#chk("band(from_scale(quarter_stars(267), 5))")[Good]. 267 shows as
#chk("hundred_point(267)")[76] out of 100, which converts back to
#chk("from_scale(hundred_point(267), 100)")[266].

== Aggregation

Several scores for the same thing combine into one by taking their mean, rounded once, after the division. The
mean of 267 and 280 is 273.5 and the aggregate is #chk("aggregate([267, 280])")[274]. The mean of 70 and 71 is
70.5, so the aggregate is #chk("aggregate([70, 71])")[71], which is #chk("band(aggregate([70, 71]))")[Fair].
There is no "273.5/350".

= Data <sec:data>

#sample_notice

#if stats.source == "sample" [
  #v(0.4em)
  The ratings file used for the figures below is `paper/sample-ratings.csv`: a set of invented titles with
  invented authors. It exists so that the paper builds and the numbers can be checked. A real export replaces it
  by running the script with the real file and without the `--sample` flag.
] else [
  The figures below come from a ratings export.
]

The input is a CSV file with the columns `Title`, `Authors`, `Read Status`, `Dates Read`, `Star Rating`,
`Review` and `C3L Rating`. #stats.rows rows were read. A row is rated when its `C3L Rating` holds a valid
score, and #stats.count_rated of them are. The script `scripts/ratings_stats.py` computes every statistic with
exact integer and fraction arithmetic and writes `paper/stats.json`, which this paper loads when it is built.

= Results

#let band_of(w) = stats.bands.find(b => b.low <= w and w <= b.high).band

#figure(
  grid-table(
    (1fr, 1fr, 1fr, 1fr, 1fr, 1fr),
    [*Rated*], [*Mean*], [*Median*], [*Minimum*], [*Maximum*], [*Std. deviation*],
    [#stats.count_rated], [#stats.mean], [#stats.median], [#stats.min], [#stats.max], [#stats.standard_deviation],
  ),
  caption: [Summary of the rated scores. The mean is the C3L aggregate. The median of an even count is the
  aggregate of the two middle scores. The standard deviation is the sample standard deviation, rounded half up to
  a whole number, so no figure has a decimal.],
)

The mean, #stats.mean, falls in the #band_of(stats.mean) band, and the median, #stats.median, in the
#band_of(stats.median) band.

#figure(
  grid-table(
    (1fr, auto, auto, auto, auto),
    [*Band*], [*Lowest*], [*Highest*], [*Count*], [*Share*],
    ..stats.bands.map(b => (
      [#b.band], [#b.low], [#b.high], [#b.count], [#b.share_percent#sym.percent],
    )).flatten(),
  ),
  caption: [Rated scores by band.],
)

#let histogram(bins) = {
  let peak = calc.max(..bins.map(b => b.count))
  let height = 4.2cm
  let cols = bins.len()
  block(width: 100%, breakable: false, {
    grid(
      columns: (auto, 1fr),
      column-gutter: 4pt,
      {
        set text(size: 7pt, fill: grey)
        block(height: height, align(top + right)[#peak])
        v(-0.2em)
        align(right)[0]
      },
      {
        grid(
          columns: (1fr,) * cols,
          column-gutter: 1.5pt,
          rows: height,
          ..bins.map(b => align(bottom, rect(
            width: 100%,
            height: if peak == 0 { 0pt } else { height * b.count / peak },
            fill: accent,
            stroke: none,
          ))),
        )
        line(length: 100%, stroke: 0.6pt + grey)
        v(2pt)
        grid(
          columns: (1fr,) * 5,
          ..stats.bands.map(b => align(center, text(size: 7.5pt, fill: grey)[#b.band \ #b.low to #b.high])),
        )
      },
    )
  })
}

#figure(
  histogram(stats.histogram),
  caption: [Rated scores in #stats.histogram.len() bins of #stats.histogram_bin_width scores each. The tallest bar
  stands for #calc.max(..stats.histogram.map(b => b.count)) scores.],
)

Of the #stats.star_agreement.compared rows that have both a star rating and a C3L rating,
#stats.star_agreement.matched carry exactly the star rating that the quarter-star display gives for the score,
an agreement rate of #stats.star_agreement.rate_percent#sym.percent.

= Discussion

The scale keeps one rule throughout: integers from 1 to 350, and round half up. That rule is what makes the
conversions in this paper reproducible, and the specification ties every number in it to a reference
implementation with tests.

Conversion to a coarser scale is lossy by design. A quarter-star display has 20 values and C3L has 350, so about
17 or 18 scores share each displayed value, and converting back lands on one of them. The round trips above stay in
the same band, but a quarter-star round trip does not always do so. Of the 350 scores, #chk("len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])")[32] come back
one band lower: #chk("min(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))")[71] to #chk("max(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))")[78], #chk("min(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))")[141] to #chk("max(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))")[148], #chk("min(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))")[211] to #chk("max(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))")[218] and #chk("min(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))")[281] to #chk("max(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))")[288]. These are the first eight scores of the #chk("band(71)")[Fair], #chk("band(141)")[Average], #chk("band(211)")[Good] and #chk("band(281)")[Excellent] bands. No score comes back in a higher
band, and none moves by more than one band. A program that needs the band has to keep the score itself, not a
rounded display of it.

The agreement rate in the Results section measures how often a separate 5-star rating matches the quarter-star
value of the C3L score. A low rate would not be an error: the 5-star rating and the C3L score are two separate
judgements, and the 350 points exist to record the difference.

#if stats.source == "sample" [
  Every statement in this paper about a distribution, a mean or an agreement rate describes the invented sample
  and says nothing about real ratings. The Results section reports only what a ratings file contains, and
  becomes a result once the script is run on a real export.
] else [
  The Results section describes one rater's export and does not support claims about other raters.
]

= References

+ WPTK. _The 350-Star Rating System._ #link("https://wptk.org/350.html")
+ WPTK. _C3L: The 350-Star Rating System_, specification. #link("https://wptk.github.io/C3L/spec/")
+ WPTK. _C3L_, reference implementation and sources. #link("https://github.com/WPTK/C3L")
