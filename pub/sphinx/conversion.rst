.. _conversion:

Conversion
==========

.. _to-reference-scale:

To a reference scale
--------------------

.. _algo-to-scale:

To *convert to a reference scale* a score W, given the scale's maximum M:

#. If M is not greater than 0, return failure.
#. Return W × M ÷ 350.

The result is a value on the reference scale, not a C3L score, so it can have decimals. The algorithm itself does not round. A program that shows the result with a fixed number of decimals MUST round at the last decimal shown, with exact halves going up.

.. note::

   W ÷ 350 is the score normalized to the range 0 to 1. The original proposal calls it p.

.. _from-reference-scale:

From a reference scale
----------------------

.. _algo-from-scale:

To *convert from a reference scale* a value S, given the scale's maximum M:

#. If M is not greater than 0, return failure.
#. If S is less than 0 or greater than M, return failure.
#. Let W be 350 × (S ÷ M), rounded.
#. If W is less than 1, set W to 1.
#. Return W.

The result is always a C3L score. The floor of 1 in step 4 exists because a reference scale can hold 0 and C3L cannot.

.. admonition:: Example
   :name: example-from

   7.5 on a 10-point scale is 350 × 0.75 = 262.5, which goes up to :check:`263 <from_scale('7.5', 10)>`.

   0 stars on a 5-star scale is 350 × 0 = 0, which is raised to :check:`1 <from_scale(0, 5)>`.

   .. doctest::

      >>> print(from_scale('7.5', 10))
      263
      >>> print(from_scale(0, 5))
      1

.. _common-scales:

Common reference scales
-----------------------

The table below applies the two algorithms above to six common scales. The last column converts a score of 267 and shows two decimals.

.. list-table:: Common reference scales
   :name: scale-table
   :header-rows: 1

   * - Scale
     - M
     - From C3L
     - To C3L, before rounding
     - 267 is
   * - 5-star
     - 5
     - W ÷ 70
     - 70 × S
     - :check:`3.81 <to_fixed(to_scale(267, 5), 2)>`
   * - 10-point (IMDb-style)
     - 10
     - W ÷ 35
     - 35 × S
     - :check:`7.63 <to_fixed(to_scale(267, 10), 2)>`
   * - 100-point (Metacritic-style)
     - 100
     - W ÷ 3.5
     - 3.5 × S
     - :check:`76.29 <to_fixed(to_scale(267, 100), 2)>`
   * - Percentage
     - 100
     - W ÷ 3.5, with a percent sign
     - 3.5 × S
     - :check:`76.29 <to_fixed(to_scale(267, 100), 2)>`\ %
   * - 4.0 scale (GPA-style)
     - 4
     - W ÷ 87.5
     - 87.5 × S
     - :check:`3.05 <to_fixed(to_scale(267, 4), 2)>`
   * - 3-star
     - 3
     - 3 × W ÷ 350
     - 350 × S ÷ 3
     - :check:`2.29 <to_fixed(to_scale(267, 3), 2)>`
