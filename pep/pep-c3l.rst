PEP: 9999
Title: C3L: The 350-Star Rating System
Author: WPTK
Status: Draft
Type: Informational
Content-Type: text/x-rst
Post-History: None

Abstract
========

C3L is a rating scale with 350 points. This PEP defines the valid scores and the five bands they
fall in, a text serialization (``267/350``) and its parser, how several scores are aggregated, and
how a score is converted to and from 5-star, 10-point, 100-point and other scales.

This PEP is Informational. It proposes no change to Python or to CPython.

Motivation
==========

The usual rating scales have 3, 5, 10 or 100 points. Each one pushes a rater into a few fixed
categories. C3L has 350 points. It was first described in `The 350-Star Rating System`_, and this
PEP is the precise version of that page: what counts as a score, how to write one down, and how to
turn one into the scales that everyone else uses.

.. _The 350-Star Rating System: https://wptk.org/350.html

Rationale
=========

Why 350 points
--------------

The original proposal gives four reasons:

* **Psychological effect.** An unusual number breaks the habits that come with familiar scales, so
  the rater has to think about the rating.
* **Enhanced granularity.** With 350 discrete points a rater can express small differences. Or
  just be difficult.
* **Comparative depth.** Closely rated items can be told apart, which reduces clustering.
* **Entertainment value.** Somebody has to explain the difference between a 78-star rating and a
  103-star rating.

The name
--------

350 in Roman numerals is CCCL: three Cs and an L. "C3L" is short for that. The scale is also called
the 350-star rating system.

Disclaimer
----------

The original proposal closes by describing itself as having "absolutely no backing for it" and "no
academic standing outside of unrelated degrees", from "someone who likes books but hates stars".
This PEP keeps that standing. It is exact about the arithmetic and makes no claim that 350 points
measure anything better than 5 do.

Specification
=============

The key words "MUST", "MUST NOT", "SHOULD" and "MAY" in this section are to be interpreted as
described in :rfc:`2119` and :rfc:`8174` when, and only when, they appear in all capitals. Notes,
examples, and the subsections marked non-normative contain no requirements.

Terminology
-----------

**C3L score** (or just **score**)
    An integer from 1 to 350, both inclusive.

**band**
    One of the five named ranges of scores defined in `Bands`_.

**rater**
    The person or program that assigns a score to something.

**reference scale**
    Any other rating scale that runs from 0 to a maximum greater than 0. The maximum is called
    *M*, and a value on the scale is called *S*. The 5-star scale is a reference scale with a
    maximum of 5. A value on a reference scale is not a C3L score: it can be 0 and it can have
    decimals.

**round**
    To round a number *x* is to take the largest integer that is less than or equal to
    *x* + 0.5. Exact halves go up: 262.5 rounds to |r-262-5|, and 2.5 rounds to |r-2-5|. Every use
    of "round" in this PEP has this meaning.

.. note::

   Many programming languages round exact halves to the nearest even integer by default, which
   turns 262.5 into 262. Python's built-in ``round()`` is one of them. That is not rounding as
   defined here.

In this PEP, "÷" is division, "×" is multiplication, and an *ASCII digit* is a code point from
U+0030 (0) to U+0039 (9).

Valid scores
------------

A C3L score MUST be an integer. It MUST NOT be less than 1 and MUST NOT be greater than 350.

0 is not a score. There is no way to give something no stars.

A score MUST NOT have a fractional part. Any calculation defined in this PEP that produces a
score, including `Aggregation`_ and `From a reference scale`_, rounds its result to an integer.

Bands
-----

Each score falls in exactly one of five bands. Each band covers 70 scores.

.. list-table:: The five bands
   :header-rows: 1

   * - Number
     - Band
     - Lowest score
     - Highest score
     - Description (non-normative)
   * - 1
     - Poor
     - |poor-lo|
     - |poor-hi|
     - Significant flaws, low satisfaction, font hurt brain, possibly made you question life
       choices.
   * - 2
     - Fair
     - |fair-lo|
     - |fair-hi|
     - Below average, full of errors, yet still weirdly charming, like a movie so bad it's good.
   * - 3
     - Average
     - |avg-lo|
     - |avg-hi|
     - Meets basic expectations, neutral satisfaction, the oatmeal of ratings: filling but
       forgettable.
   * - 4
     - Good
     - |good-lo|
     - |good-hi|
     - Exceeds expectations, genuinely enjoyable, would probably recommend but might not remember
       it exists.
   * - 5
     - Excellent
     - |exc-lo|
     - |exc-hi|
     - Superior quality, outstanding performance, made you feel like you discovered gravity or
       invented your own complex rating system.

The band names and their ranges are normative. The descriptions come from the original proposal and
are guidance for raters only.

Finding the band
''''''''''''''''

To find the band of a score *W*:

1. Let *n* be *W* ÷ 70, rounded up to the nearest integer.
2. Return the band whose number in the table above is *n*.

For example, 70 ÷ 70 is exactly 1, so 70 is |b70|. 71 ÷ 70 is a little more than 1 and goes up
to 2, so 71 is |b71|. In the same way 140 is |b140| and 141 is |b141|, 210 is |b210| and 211 is
|b211|, and 280 is |b280| and 281 is |b281|.

Entering a score
----------------

A rater can enter a score in three ways:

**Number input**
    The rater types the score as a number.

**Slider**
    The rater drags a control along a track that runs from 1 to 350.

**Incremental selector**
    The rater moves the score up or down in fixed steps, for example with plus and minus buttons.

Whichever method is used, the value that an input control hands on MUST be a C3L score as defined
in `Valid scores`_. In particular:

* A number input MUST NOT accept 0, a number greater than 350, a negative number, or a number with
  a fractional part. It MUST NOT quietly change such an entry into a valid score; the rater has to
  correct it.
* A slider MUST have a lowest position of 1, a highest position of 350, and a step of 1.
* An incremental selector MUST move in whole-number steps, MUST NOT go below 1 and MUST NOT go
  above 350.

An input control SHOULD show the band of the current score, and MAY show the five bands as labeled
segments of the track.

The quiz (non-normative)
''''''''''''''''''''''''

The original proposal offers five questions to help a rater settle on a score:

1. **Story development.** Did the plot unfold gracefully or trip over itself?
2. **Character depth.** Were they cardboard cutouts or oddly relatable human beings?
3. **Pacing.** Was it a sprint, a marathon, or a belly-crawl over glass?
4. **Originality.** Did this break new ground, or was it a pile of tropes?
5. **Overall enjoyment.** Would you repeat it voluntarily or under duress?

The questions have no point weights, and no calculation turns the answers into a score. They are
there to make the rater think. The score is still whatever the rater says it is.

Serialization
-------------

A C3L score is written as text in the form ``267/350``: the score, a slash, and 350.

Serializing
'''''''''''

To serialize a C3L score *W*:

1. Let *digits* be *W* in base ten, using ASCII digits, with no leading zeros, no sign and no
   decimal point.
2. Return the concatenation of *digits*, U+002F (/), and ``350``.

A program that writes C3L scores as text MUST produce exactly this output. It MUST NOT add spaces,
pad the number with zeros, or use any denominator other than 350.

Parsing
'''''''

To parse a C3L score from a string *input*:

1. If *input* does not contain exactly one U+002F (/) code point, return failure.
2. Let *numerator* be the part of *input* before the U+002F (/), and let *denominator* be the part
   after it.
3. If *denominator* is not exactly ``350``, return failure.
4. If *numerator* is the empty string, or contains a code point that is not an ASCII digit, return
   failure.
5. If the first code point of *numerator* is U+0030 (0), return failure.
6. If *numerator* is more than three code points long, return failure.
7. Let *value* be *numerator* interpreted as a base-ten integer.
8. If *value* is greater than 350, return failure.
9. Return *value*.

A parser MUST return failure for every string that this algorithm fails on. It MUST NOT trim
whitespace, accept other digits, or repair the input in any other way.

.. note::

   The check for a leading U+0030 (0) rejects both ``0/350`` and numbers with leading zeros such as
   ``0267/350``. Because the denominator has to match ``350`` exactly, ``267/5``, ``267/0350`` and
   ``267/350.0`` all fail.

.. list-table:: Parsing examples
   :header-rows: 1

   * - Input
     - Result
     - Why
   * - ``267/350``
     - |p-267|
     -
   * - ``1/350``
     - |p-1|
     -
   * - ``350/350``
     - |p-350|
     -
   * - ``0/350``
     - |p-0|
     - 0 is not a score
   * - ``0267/350``
     - |p-0267|
     - Leading zero
   * - ``351/350``
     - |p-351|
     - Greater than 350
   * - ``267/100``
     - |p-267-100|
     - Denominator is not 350
   * - ``267``
     - |p-267-noslash|
     - No slash
   * - ``267 / 350``
     - |p-267-spaces|
     - Spaces
   * - ``267.0/350``
     - |p-267-decimal|
     - Decimal point

Grammar (non-normative)
'''''''''''''''''''''''

The grammar below, in the ABNF of :rfc:`5234`, describes the same strings as the parsing algorithm
in `Parsing`_. It matches exactly the |max-score| strings from ``1/350`` to ``350/350``, and no
other string. It uses only numeric character values, so letter case plays no part. ``DIGIT`` is the
core rule of :rfc:`5234` appendix B.1: ``%x30-39``.

::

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

If the grammar and the algorithm ever disagree, the algorithm is the definition. A standalone copy
of the grammar is ``grammar/c3l.abnf`` in the repository.

Aggregation
-----------

Several scores for the same thing are combined into one by taking their mean.

To aggregate a list of scores:

1. If the list is empty, return failure.
2. Let *sum* be the sum of the items in the list.
3. Let *count* be the number of items in the list.
4. Return *sum* ÷ *count*, rounded.

The result of this algorithm is a C3L score. A program MUST NOT present an aggregate as a C3L score
with a fractional part: there is no ``273.5/350``.

The mean MUST be rounded once, after the division. A program SHOULD aggregate the original scores,
because an aggregate of aggregates can differ from the aggregate of the scores behind them.

The mean of 267 and 280 is 273.5, which lands exactly on a half and goes up: the aggregate is
|agg-267-280|.

The mean of 70 and 71 is 70.5, so the aggregate is |agg-70-71|. One |b70| score and one |b71| score
aggregate to |agg-band|.

The mean of 267, 300 and 141 is exactly |agg-267-300-141|.

Conversion
----------

To a reference scale
''''''''''''''''''''

To convert a score *W* to a reference scale with maximum *M*:

1. If *M* is not greater than 0, return failure.
2. Return *W* × *M* ÷ 350.

The result is a value on the reference scale, not a C3L score, so it can have decimals. The
algorithm itself does not round. A program that shows the result with a fixed number of decimals
MUST round at the last decimal shown, with exact halves going up.

*W* ÷ 350 is the score normalized to the range 0 to 1. The original proposal calls it *p*.

From a reference scale
''''''''''''''''''''''

To convert a value *S* on a reference scale with maximum *M* to a C3L score:

1. If *M* is not greater than 0, return failure.
2. If *S* is less than 0 or greater than *M*, return failure.
3. Let *W* be 350 × (*S* ÷ *M*), rounded.
4. If *W* is less than 1, set *W* to 1.
5. Return *W*.

The result is always a C3L score. The floor of 1 in step 4 exists because a reference scale can hold
0 and C3L cannot.

7.5 on a 10-point scale is 350 × 0.75 = 262.5, which goes up to |from-7-5|.

0 stars on a 5-star scale is 350 × 0 = 0, which is raised to |from-0-5|.

Common reference scales
'''''''''''''''''''''''

The table below applies the two algorithms above to six common scales. The last column converts a
score of 267 and shows two decimals.

.. list-table:: Common reference scales
   :header-rows: 1

   * - Scale
     - *M*
     - From C3L
     - To C3L, before rounding
     - 267 is
   * - 5-star
     - 5
     - *W* ÷ 70
     - 70 × *S*
     - |sc5|
   * - 10-point (IMDb-style)
     - 10
     - *W* ÷ 35
     - 35 × *S*
     - |sc10|
   * - 100-point (Metacritic-style)
     - 100
     - *W* ÷ 3.5
     - 3.5 × *S*
     - |sc100|
   * - Percentage
     - 100
     - *W* ÷ 3.5, with a percent sign
     - 3.5 × *S*
     - |sc100|\ %
   * - 4.0 scale (GPA-style)
     - 4
     - *W* ÷ 87.5
     - 87.5 × *S*
     - |sc4|
   * - 3-star
     - 3
     - 3 × *W* ÷ 350
     - 350 × *S* ÷ 3
     - |sc3|

Rounded variants
----------------

Most sites that show stars show them in fixed steps. This section defines four common displays.
Each takes a score *W* and returns a value on a reference scale.

5-star with half-stars
''''''''''''''''''''''

To find the half-star value of a score *W*:

1. Let *stars* be *W* ÷ 70.
2. Return (*stars* × 2, rounded) ÷ 2.

The result is one of 0, 0.5, 1.0 and so on up to 5.0.

.. note::

   Scores from 1 to |half-zero-max| have a half-star value of 0. That 0 is a value on the 5-star
   scale. It is not a C3L score, and converting it back gives |from-0-5|.

5-star with quarter-stars
'''''''''''''''''''''''''

This is the StoryGraph-style display: steps of 0.25, a lowest value of 0.25 and a highest value of
5.00.

To find the quarter-star value of a score *W*:

1. Let *stars* be *W* ÷ 70.
2. Let *quarters* be (*stars* × 4, rounded) ÷ 4.
3. If *quarters* is less than 0.25, set *quarters* to 0.25.
4. If *quarters* is greater than 5.00, set *quarters* to 5.00.
5. Return *quarters*.

.. note::

   The clamp in step 3 only changes the result for scores from |clamp-lo| to |clamp-hi|, which
   would otherwise come out as 0.00. A score of 9 already reaches |q9| by rounding. The clamp in
   step 4 never changes the result, because the highest score, 350, is exactly |q350|.

.. note::

   Converting a quarter-star value back with `From a reference scale`_ does not always give a
   score in the starting band. Of the 350 scores, |rt-count| come back one band lower: |rt-lo1| to
   |rt-hi1|, |rt-lo2| to |rt-hi2|, |rt-lo3| to |rt-hi3| and |rt-lo4| to |rt-hi4|. These are the
   first eight scores of the |b71|, |b141|, |b211| and |b281| bands. No score comes back in a higher
   band, and none moves by more than one band. A program that needs the band has to keep the score
   itself, not a rounded display of it.

10-point with one decimal
'''''''''''''''''''''''''

To find the one-decimal 10-point value of a score *W*:

1. Let *points* be *W* ÷ 35.
2. Return (*points* × 10, rounded) ÷ 10.

100-point integer
'''''''''''''''''

To find the integer 100-point value of a score *W*:

1. Let *points* be *W* ÷ 3.5.
2. Return *points*, rounded.

.. note::

   For an integer *W*, none of the four variants in this section ever has to round an exact half.
   The rule that halves go up only decides results in `Aggregation`_ and `From a reference scale`_.

Programming interface
---------------------

This section defines the interface ``C3LScore`` for environments that use `Web IDL`_, such as
JavaScript. It adds no new rules: each member is defined by the algorithm it names. An
implementation that exposes this interface MUST follow this section. Other implementations are not
required to expose it.

::

    enum BandName { "Poor", "Fair", "Average", "Good", "Excellent" };

    [Exposed=*]
    interface C3LScore {
      constructor(any score);

      readonly attribute unsigned short value;
      readonly attribute BandName band;
      readonly attribute double halfStars;
      readonly attribute double quarterStars;
      readonly attribute double tenPoint;
      readonly attribute unsigned short hundredPoint;

      static C3LScore parse(DOMString input);
      static C3LScore aggregate(sequence<C3LScore> scores);
      static C3LScore fromScale(double value, double max);

      double toScale(double max);

      stringifier;
    };

A standalone copy of the IDL is ``idl/c3l.webidl`` in the repository.

.. _Web IDL: https://webidl.spec.whatwg.org/

An object of this interface always holds a C3L score. No operation produces an object with a value
that is not one. Every failure described below is a thrown exception, never a return value.

Errors
''''''

The interface throws three kinds of exception:

* A ``TypeError`` when an argument is not of the type that the member needs.
* A ``RangeError`` when an argument has the right type but is not an allowed value: a number that
  is not a valid C3L score, a scale maximum that is not greater than 0, or a value outside its
  scale.
* A ``SyntaxError`` exception when a string is not a conforming C3L string.

Members
'''''''

``new C3LScore(score)``
    1. If *score* is not a Number, throw a ``TypeError``.
    2. If *score* is not an integer from 1 to 350, throw a ``RangeError``. In particular, NaN, the
       infinities, 0, 351 and any number with a fractional part are not scores. The value is not
       rounded or converted.
    3. Set this's ``value`` to *score*.

    A string such as ``267`` is not a Number and is not converted.

``value``
    The C3L score that the object holds.

``band``
    The result of `Finding the band`_ for ``value``, as one of the five strings of ``BandName``.

``halfStars``
    The half-star value of ``value``, from `5-star with half-stars`_.

``quarterStars``
    The quarter-star value of ``value``, from `5-star with quarter-stars`_.

``tenPoint``
    The one-decimal 10-point value of ``value``, from `10-point with one decimal`_.

``hundredPoint``
    The integer 100-point value of ``value``, from `100-point integer`_.

The three attributes that hold decimals are the ``double`` nearest to the exact result of the named
algorithm. The exact result and the displayed digits are still the ones the algorithm gives: for
example, the ``double`` nearest to 7.6 is shown as 7.6.

``parse(input)``, static
    1. Let *result* be the result of parsing a C3L score, from `Parsing`_, from *input*.
    2. If *result* is failure, throw a ``SyntaxError`` exception.
    3. Return a new ``C3LScore`` whose ``value`` is *result*.

``aggregate(scores)``, static
    1. Let *result* be the result of aggregating, as in `Aggregation`_, the ``value`` of each item
       of *scores*.
    2. If *result* is failure, throw a ``RangeError``.
    3. Return a new ``C3LScore`` whose ``value`` is *result*.

    A ``TypeError`` is thrown, by the conversion of the argument, for an item that is not a
    ``C3LScore``. Plain numbers are aggregated by constructing a ``C3LScore`` from each.

``toScale(max)``
    1. Let *result* be the result of converting to a reference scale, as in `To a reference
       scale`_, the ``value``, given *max*.
    2. If *result* is failure, throw a ``RangeError``.
    3. Return *result*.

    The result is not rounded to decimals. *max* is a ``double``, so a ``TypeError`` is thrown for
    NaN and the infinities.

``fromScale(value, max)``, static
    1. Let *result* be the result of converting from a reference scale, as in `From a reference
       scale`_, *value*, given *max*.
    2. If *result* is failure, throw a ``RangeError``.
    3. Return a new ``C3LScore`` whose ``value`` is *result*.

    *value* and *max* are ``double`` values, so a ``TypeError`` is thrown for NaN and the
    infinities. Each is read as the shortest decimal that gives back the same ``double``, which is
    what ToString gives: 0.25 means exactly 1/4, not the binary value nearest to it.

The stringification behavior of ``C3LScore`` returns the result of serializing ``value``, as in
`Serializing`_.

.. note::

   A ``double`` cannot hold every exact result of ``toScale()``. A program that shows a fixed number
   of decimals, and has to round an exact half at the last decimal, needs the exact fraction from
   `To a reference scale`_ and not the ``double``.

For example, ``new C3LScore(267)`` has a ``value`` of 267, a ``band`` of |b267| and a
``hundredPoint`` of |h100-val|. Its ``quarterStars`` is |q-val|, and converting it to a string
gives |ser267|.

``C3LScore.parse("267/350")`` returns an object equal to that one. ``C3LScore.parse("0267/350")``
throws a ``SyntaxError`` exception. ``new C3LScore(0)`` and ``new C3LScore(267.5)`` throw a
``RangeError``, and ``new C3LScore("267")`` throws a ``TypeError``.

``C3LScore.fromScale(7.5, 10).value`` is |from-7-5|.

Worked examples (non-normative)
-------------------------------

A score of 267
''''''''''''''

Take a score of 267.

* It is a valid score: an integer from 1 to 350.
* 267 ÷ 70 is about 3.81, which goes up to 4, so its band is number 4, |b267| (|good-lo| to
  |good-hi|).
* It serializes as ``267/350``, which is |ser267|.

On the common reference scales, to two decimals:

* 5-star: 267 ÷ 70 = |sc5|
* 10-point: 267 ÷ 35 = |sc10|
* 100-point: 267 ÷ 3.5 = |sc100|
* Percentage: |sc100|\ %
* 4.0 scale: 267 ÷ 87.5 = |sc4|
* 3-star: 3 × 267 ÷ 350 = |sc3|

The rounded variants:

* Raw 5-star value: 267 ÷ 70 ≈ |raw5|
* Half-stars: 2 × the raw value ≈ |raw5x2|, which rounds to |h-round|, and 8 ÷ 2 = |h-val|
* Quarter-stars: 4 × the raw value ≈ |raw5x4|, which rounds to |q-round|, and 15 ÷ 4 = |q-val|
* 10-point with one decimal: 267 ÷ 35 ≈ |t-raw|, shown as |t-val|
* 100-point integer: 267 ÷ 3.5 ≈ |h100-raw|, shown as |h100-val|

Coming back from another scale
''''''''''''''''''''''''''''''

Rounded displays lose information, so a round trip does not always return the starting score.

* 7.5 out of 10 converts to 350 × 0.75 = 262.5, which is |from-7-5|.
* 267 shows as |q-val| quarter-stars. Converting 3.75 stars back gives 350 × 0.75 = 262.5, which is
  |from-q267|, not 267. Both are |band-from-q267|.
* 267 shows as |h-val| half-stars. Converting 4 stars back gives |from-h267|.
* 267 shows as |h100-val| out of 100. Converting 76 back gives |from-h100|.
* 71 is |b71| and shows as |q71| quarter-stars. Converting 1 star back gives |from-q71|, which is
  |band-from-q71|. A quarter-star round trip lowers the band for |rt-count| of the 350 scores; see
  `5-star with quarter-stars`_.

The bottom of the scale
'''''''''''''''''''''''

* A score of 5 is 5 ÷ 70 ≈ |bottom-raw| stars. Rounded to quarter-stars that is 0.00, and the
  clamp raises it to |q5|. The same happens for every score from 1 to 8.
* Converting 0.25 stars back gives 350 × 0.05 = 17.5, which is |from-0-25|.
* Converting 0 on any reference scale gives |from-0-100|, never 0.

Aggregates on a half
''''''''''''''''''''

* 267 and 280: mean 273.5, aggregate |agg-267-280|.
* 1 and 2: mean 1.5, aggregate |agg-1-2|.
* 262 and 263: mean 262.5, aggregate |agg-262-263|.
* 1 and 350: mean 175.5, aggregate |agg-1-350|.

Conformance classes
-------------------

This PEP defines requirements for four kinds of thing.

**Conforming C3L score**
    A value that meets the requirements of `Valid scores`_.

**Conforming C3L string**
    A string for which the parsing algorithm in `Parsing`_ does not return failure.

**Conforming C3L producer**
    A program that writes scores as text. Everything it writes as a score MUST be a conforming C3L
    string, produced as described in `Serializing`_. If it offers input controls, they MUST meet the
    requirements of `Entering a score`_.

**Conforming C3L processor**
    A program that reads, combines or converts scores. It MUST parse as described in `Parsing`_,
    aggregate as described in `Aggregation`_, and convert as described in `Conversion`_ and
    `Rounded variants`_, for each of those operations that it supports. It MUST round as defined in
    `Terminology`_ wherever those sections say "rounded".

A program MAY implement the algorithms in this PEP in any way, as long as the results are the same
as the results of the algorithms as written.

Backwards Compatibility
=======================

This PEP changes nothing in Python, so there is nothing to be compatible with. The definitions here
are the ones in the C3L specification and its other editions, and they are meant to stay identical
to them.

Security Implications
=====================

A parser that accepts more than the syntax in `Serialization`_, or repairs its input, can read the
same text as different scores in different programs. The requirement in `Parsing`_ that a parser
fail on every string the algorithm fails on, and that it neither trim whitespace nor accept other
digits, keeps the reading of a serialized score the same everywhere.

Rounding half to even instead of half up changes results at exact halves, for example 262.5 and
273.5. Two programs that differ in this way produce different scores from the same input.
`Terminology`_ defines the rounding that every program is to use.

A score is a number chosen by a rater. This PEP defines no way to check that a score was given
honestly, and no protection against a rater who gives many scores. `Aggregation`_ takes the mean of
the scores it is given, so a single score of 1 or 350 moves the result.

Reference Implementation
========================

A reference implementation in Python, with no dependencies, is in the ``src/c3l`` package of the
`WPTK/C3L repository <https://github.com/WPTK/C3L>`_. Its tests check every number in the
C3L specification and in this PEP.

Copyright
=========

This document is licensed under the MIT license. See the ``LICENSE`` file in the WPTK/C3L
repository.

.. |r-262-5| replace:: 263
.. |r-2-5| replace:: 3
.. |poor-lo| replace:: 1
.. |poor-hi| replace:: 70
.. |fair-lo| replace:: 71
.. |fair-hi| replace:: 140
.. |avg-lo| replace:: 141
.. |avg-hi| replace:: 210
.. |good-lo| replace:: 211
.. |good-hi| replace:: 280
.. |exc-lo| replace:: 281
.. |exc-hi| replace:: 350
.. |b70| replace:: Poor
.. |b71| replace:: Fair
.. |b140| replace:: Fair
.. |b141| replace:: Average
.. |b210| replace:: Average
.. |b211| replace:: Good
.. |b280| replace:: Good
.. |b281| replace:: Excellent
.. |p-267| replace:: 267
.. |p-1| replace:: 1
.. |p-350| replace:: 350
.. |p-0| replace:: failure
.. |p-0267| replace:: failure
.. |p-351| replace:: failure
.. |p-267-100| replace:: failure
.. |p-267-noslash| replace:: failure
.. |p-267-spaces| replace:: failure
.. |p-267-decimal| replace:: failure
.. |agg-267-280| replace:: 274
.. |agg-70-71| replace:: 71
.. |agg-band| replace:: Fair
.. |agg-267-300-141| replace:: 236
.. |agg-1-2| replace:: 2
.. |agg-262-263| replace:: 263
.. |agg-1-350| replace:: 176
.. |from-7-5| replace:: 263
.. |from-0-5| replace:: 1
.. |from-0-100| replace:: 1
.. |from-0-25| replace:: 18
.. |from-q267| replace:: 263
.. |from-h267| replace:: 280
.. |from-h100| replace:: 266
.. |band-from-q267| replace:: Good
.. |rt-count| replace:: 32
.. |q71| replace:: 1.00
.. |from-q71| replace:: 70
.. |band-from-q71| replace:: Poor
.. |rt-lo1| replace:: 71
.. |rt-hi1| replace:: 78
.. |rt-lo2| replace:: 141
.. |rt-hi2| replace:: 148
.. |rt-lo3| replace:: 211
.. |rt-hi3| replace:: 218
.. |rt-lo4| replace:: 281
.. |rt-hi4| replace:: 288
.. |sc5| replace:: 3.81
.. |sc10| replace:: 7.63
.. |sc100| replace:: 76.29
.. |sc4| replace:: 3.05
.. |sc3| replace:: 2.29
.. |half-zero-max| replace:: 17
.. |clamp-lo| replace:: 1
.. |clamp-hi| replace:: 8
.. |q9| replace:: 0.25
.. |q350| replace:: 5.00
.. |q5| replace:: 0.25
.. |b267| replace:: Good
.. |ser267| replace:: 267/350
.. |raw5| replace:: 3.8143
.. |raw5x2| replace:: 7.6286
.. |h-round| replace:: 8
.. |h-val| replace:: 4.0
.. |raw5x4| replace:: 15.2571
.. |q-round| replace:: 15
.. |q-val| replace:: 3.75
.. |t-raw| replace:: 7.6286
.. |t-val| replace:: 7.6
.. |h100-raw| replace:: 76.2857
.. |h100-val| replace:: 76
.. |bottom-raw| replace:: 0.0714
.. |max-score| replace:: 350
