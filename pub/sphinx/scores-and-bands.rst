.. _scores-and-bands:

Scores and bands
================

.. _valid-scores:

Valid scores
------------

A C3L score MUST be an integer. It MUST NOT be less than 1 and MUST NOT be greater than 350.

0 is not a score. There is no way to give something no stars.

A score MUST NOT have a fractional part. Any calculation defined in this document that produces a score, including aggregation (:ref:`Aggregation <aggregation>`) and conversion from a reference scale (:ref:`From a reference scale <from-reference-scale>`), rounds its result to an integer.

.. _bands:

Bands
-----

Each score falls in exactly one of five bands. Each band covers 70 scores.

.. list-table:: The five bands
   :name: band-table
   :header-rows: 1

   * - Number
     - Band
     - Lowest score
     - Highest score
     - Description (non-normative)
   * - 1
     - Poor
     - :check:`1 <band_range('Poor')[0]>`
     - :check:`70 <band_range('Poor')[1]>`
     - Significant flaws, low satisfaction, font hurt brain, possibly made you question life choices.
   * - 2
     - Fair
     - :check:`71 <band_range('Fair')[0]>`
     - :check:`140 <band_range('Fair')[1]>`
     - Below average, full of errors, yet still weirdly charming, like a movie so bad it's good.
   * - 3
     - Average
     - :check:`141 <band_range('Average')[0]>`
     - :check:`210 <band_range('Average')[1]>`
     - Meets basic expectations, neutral satisfaction, the oatmeal of ratings: filling but forgettable.
   * - 4
     - Good
     - :check:`211 <band_range('Good')[0]>`
     - :check:`280 <band_range('Good')[1]>`
     - Exceeds expectations, genuinely enjoyable, would probably recommend but might not remember it exists.
   * - 5
     - Excellent
     - :check:`281 <band_range('Excellent')[0]>`
     - :check:`350 <band_range('Excellent')[1]>`
     - Superior quality, outstanding performance, made you feel like you discovered gravity or invented your own complex rating system.

The band names and their ranges are normative. The descriptions come from the original proposal and are guidance for raters only.

.. _finding-the-band:

Finding the band
----------------

.. _algo-band:

To *find the band* of a score W:

#. Let n be W ÷ 70, rounded up to the nearest integer.
#. Return the band whose number in the band table is n.

.. admonition:: Example
   :name: example-band-boundaries

   70 ÷ 70 is exactly 1, so 70 is :check:`Poor <band(70)>`. 71 ÷ 70 is a little more than 1 and goes up to 2, so 71 is :check:`Fair <band(71)>`. In the same way 140 is :check:`Fair <band(140)>` and 141 is :check:`Average <band(141)>`, 210 is :check:`Average <band(210)>` and 211 is :check:`Good <band(211)>`, and 280 is :check:`Good <band(280)>` and 281 is :check:`Excellent <band(281)>`.

   .. doctest::

      >>> print(band(70))
      Poor
      >>> print(band(71))
      Fair
      >>> print(band(140))
      Fair
      >>> print(band(141))
      Average
      >>> print(band(210))
      Average
      >>> print(band(211))
      Good
      >>> print(band(280))
      Good
      >>> print(band(281))
      Excellent
