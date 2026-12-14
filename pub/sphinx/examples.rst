.. _examples:

Worked examples
===============

*This section is non-normative.*

.. _example-267:

A score of 267
--------------

Take a score of 267.

* It is a valid score: an integer from 1 to 350.
* 267 ÷ 70 is about 3.81, which goes up to 4, so its band is number 4, :check:`Good <band(267)>` (:check:`211 <band_range('Good')[0]>` to :check:`280 <band_range('Good')[1]>`).
* It serializes as ``{{serialize(267)}}``.

On the common reference scales, to two decimals:

* 5-star: 267 ÷ 70 = :check:`3.81 <to_fixed(to_scale(267, 5), 2)>`
* 10-point: 267 ÷ 35 = :check:`7.63 <to_fixed(to_scale(267, 10), 2)>`
* 100-point: 267 ÷ 3.5 = :check:`76.29 <to_fixed(to_scale(267, 100), 2)>`
* Percentage: :check:`76.29 <to_fixed(to_scale(267, 100), 2)>`\ %
* 4.0 scale: 267 ÷ 87.5 = :check:`3.05 <to_fixed(to_scale(267, 4), 2)>`
* 3-star: 3 × 267 ÷ 350 = :check:`2.29 <to_fixed(to_scale(267, 3), 2)>`

The rounded variants:

* Raw 5-star value: 267 ÷ 70 ≈ :check:`3.8143 <to_fixed(to_scale(267, 5), 4)>`
* Half-stars: 2 × the raw value ≈ :check:`7.6286 <to_fixed(to_scale(267, 5) * 2, 4)>`, which rounds to :check:`8 <round_half_up(to_scale(267, 5) * 2)>`, and 8 ÷ 2 = :check:`4.0 <to_fixed(half_stars(267), 1)>`
* Quarter-stars: 4 × the raw value ≈ :check:`15.2571 <to_fixed(to_scale(267, 5) * 4, 4)>`, which rounds to :check:`15 <round_half_up(to_scale(267, 5) * 4)>`, and 15 ÷ 4 = :check:`3.75 <to_fixed(quarter_stars(267), 2)>`
* 10-point with one decimal: 267 ÷ 35 ≈ :check:`7.6286 <to_fixed(to_scale(267, 10), 4)>`, shown as :check:`7.6 <to_fixed(ten_point(267), 1)>`
* 100-point integer: 267 ÷ 3.5 ≈ :check:`76.2857 <to_fixed(to_scale(267, 100), 4)>`, shown as :check:`76 <hundred_point(267)>`

.. doctest::

   >>> print(band(267))
   Good
   >>> print(band_range('Good')[0])
   211
   >>> print(band_range('Good')[1])
   280
   >>> print(to_fixed(to_scale(267, 5), 2))
   3.81
   >>> print(to_fixed(to_scale(267, 10), 2))
   7.63
   >>> print(to_fixed(to_scale(267, 100), 2))
   76.29
   >>> print(to_fixed(to_scale(267, 4), 2))
   3.05
   >>> print(to_fixed(to_scale(267, 3), 2))
   2.29
   >>> print(to_fixed(to_scale(267, 5), 4))
   3.8143
   >>> print(to_fixed(to_scale(267, 5) * 2, 4))
   7.6286
   >>> print(round_half_up(to_scale(267, 5) * 2))
   8
   >>> print(to_fixed(half_stars(267), 1))
   4.0
   >>> print(to_fixed(to_scale(267, 5) * 4, 4))
   15.2571
   >>> print(round_half_up(to_scale(267, 5) * 4))
   15
   >>> print(to_fixed(quarter_stars(267), 2))
   3.75
   >>> print(to_fixed(to_scale(267, 10), 4))
   7.6286
   >>> print(to_fixed(ten_point(267), 1))
   7.6
   >>> print(to_fixed(to_scale(267, 100), 4))
   76.2857
   >>> print(hundred_point(267))
   76

.. _example-round-trip:

Coming back from another scale
------------------------------

Rounded displays lose information, so a round trip does not always return the starting score.

* 7.5 out of 10 converts to 350 × 0.75 = 262.5, which is :check:`263 <from_scale('7.5', 10)>`.
* 267 shows as :check:`3.75 <to_fixed(quarter_stars(267), 2)>` quarter-stars. Converting 3.75 stars back gives 350 × 0.75 = 262.5, which is :check:`263 <from_scale(quarter_stars(267), 5)>`, not 267. Both are :check:`Good <band(from_scale(quarter_stars(267), 5))>`.
* 71 is :check:`Fair <band(71)>` and shows as :check:`1.00 <to_fixed(quarter_stars(71), 2)>` quarter-stars. Converting 1 star back gives :check:`70 <from_scale(quarter_stars(71), 5)>`, which is :check:`Poor <band(from_scale(quarter_stars(71), 5))>`. A quarter-star round trip lowers the band for :check:`32 <len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)])>` of the 350 scores; see :ref:`5-star with quarter-stars <quarter-stars>`.
* 267 shows as :check:`4.0 <to_fixed(half_stars(267), 1)>` half-stars. Converting 4 stars back gives :check:`280 <from_scale(half_stars(267), 5)>`.
* 267 shows as :check:`76 <hundred_point(267)>` out of 100. Converting 76 back gives :check:`266 <from_scale(hundred_point(267), 100)>`.

.. doctest::

   >>> print(from_scale('7.5', 10))
   263
   >>> print(to_fixed(quarter_stars(267), 2))
   3.75
   >>> print(from_scale(quarter_stars(267), 5))
   263
   >>> print(band(from_scale(quarter_stars(267), 5)))
   Good
   >>> print(band(71))
   Fair
   >>> print(to_fixed(quarter_stars(71), 2))
   1.00
   >>> print(from_scale(quarter_stars(71), 5))
   70
   >>> print(band(from_scale(quarter_stars(71), 5)))
   Poor
   >>> print(len([w for w in range(1, 351) if band(from_scale(quarter_stars(w), 5)) != band(w)]))
   32
   >>> print(to_fixed(half_stars(267), 1))
   4.0
   >>> print(from_scale(half_stars(267), 5))
   280
   >>> print(hundred_point(267))
   76
   >>> print(from_scale(hundred_point(267), 100))
   266

.. _example-bottom:

The bottom of the scale
-----------------------

* A score of 5 is 5 ÷ 70 ≈ :check:`0.0714 <to_fixed(to_scale(5, 5), 4)>` stars. Rounded to quarter-stars that is 0.00, and the clamp raises it to :check:`0.25 <to_fixed(quarter_stars(5), 2)>`. The same happens for every score from 1 to 8.
* Converting 0.25 stars back gives 350 × 0.05 = 17.5, which is :check:`18 <from_scale('0.25', 5)>`.
* Converting 0 on any reference scale gives :check:`1 <from_scale(0, 100)>`, never 0.

.. doctest::

   >>> print(to_fixed(to_scale(5, 5), 4))
   0.0714
   >>> print(to_fixed(quarter_stars(5), 2))
   0.25
   >>> print(from_scale('0.25', 5))
   18
   >>> print(from_scale(0, 100))
   1

.. _example-aggregates:

Aggregates on a half
--------------------

* 267 and 280: mean 273.5, aggregate :check:`274 <aggregate([267, 280])>`.
* 1 and 2: mean 1.5, aggregate :check:`2 <aggregate([1, 2])>`.
* 262 and 263: mean 262.5, aggregate :check:`263 <aggregate([262, 263])>`.
* 1 and 350: mean 175.5, aggregate :check:`176 <aggregate([1, 350])>`.

.. doctest::

   >>> print(aggregate([267, 280]))
   274
   >>> print(aggregate([1, 2]))
   2
   >>> print(aggregate([262, 263]))
   263
   >>> print(aggregate([1, 350]))
   176
