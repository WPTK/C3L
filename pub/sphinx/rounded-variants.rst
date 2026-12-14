.. _rounded-variants:

Rounded variants
================

Most sites that show stars show them in fixed steps. This section defines four common displays. Each takes a score W and returns a value on a reference scale.

.. _half-stars:

5-star with half-stars
----------------------

.. _algo-half:

To find the *half-star value* of a score W:

#. Let stars be W ÷ 70.
#. Return (stars × 2, rounded) ÷ 2.

The result is one of 0, 0.5, 1.0 and so on up to 5.0.

.. note::

   Scores from 1 to :check:`17 <max(w for w in range(1, 351) if half_stars(w) == 0)>` have a half-star value of 0. That 0 is a value on the 5-star scale. It is not a C3L score, and converting it back gives :check:`1 <from_scale(0, 5)>`.

.. _quarter-stars:

5-star with quarter-stars
-------------------------

This is the StoryGraph-style display: steps of 0.25, a lowest value of 0.25 and a highest value of 5.00.

.. _algo-quarter:

To find the *quarter-star value* of a score W:

#. Let stars be W ÷ 70.
#. Let quarters be (stars × 4, rounded) ÷ 4.
#. If quarters is less than 0.25, set quarters to 0.25.
#. If quarters is greater than 5.00, set quarters to 5.00.
#. Return quarters.

.. note::

   The clamp in step 3 only changes the result for scores from :check:`1 <min(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)>` to :check:`8 <max(w for w in range(1, 351) if round_half_up(to_scale(w, 5) * 4) == 0)>`, which would otherwise come out as 0.00. A score of 9 already reaches :check:`0.25 <to_fixed(quarter_stars(9), 2)>` by rounding. The clamp in step 4 never changes the result, because the highest score, 350, is exactly :check:`5.00 <to_fixed(quarter_stars(350), 2)>`.

.. note::

   Converting a quarter-star value back with the conversion from a reference scale does not always give a score in the starting band. Of the 350 scores, :check:`32 <len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])>` come back one band lower: :check:`71 <min(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))>` to :check:`78 <max(w for w in range(71, 141) if band(from_scale(quarter_stars(w), 5)) != band(w))>`, :check:`141 <min(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))>` to :check:`148 <max(w for w in range(141, 211) if band(from_scale(quarter_stars(w), 5)) != band(w))>`, :check:`211 <min(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))>` to :check:`218 <max(w for w in range(211, 281) if band(from_scale(quarter_stars(w), 5)) != band(w))>` and :check:`281 <min(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))>` to :check:`288 <max(w for w in range(281, 351) if band(from_scale(quarter_stars(w), 5)) != band(w))>`. These are the first eight scores of the Fair, Average, Good and Excellent bands. No score comes back in a higher band, and none moves by more than one band. A program that needs the band has to keep the score itself, not a rounded display of it.

.. _ten-point:

10-point with one decimal
-------------------------

.. _algo-ten:

To find the *one-decimal 10-point value* of a score W:

#. Let points be W ÷ 35.
#. Return (points × 10, rounded) ÷ 10.

.. _hundred-point:

100-point integer
-----------------

.. _algo-hundred:

To find the *integer 100-point value* of a score W:

#. Let points be W ÷ 3.5.
#. Return points, rounded.

.. note::

   For an integer W, none of the four variants in this section ever has to round an exact half. The rule that halves go up only decides results in :ref:`Aggregation <aggregation>` and :ref:`From a reference scale <from-reference-scale>`.
