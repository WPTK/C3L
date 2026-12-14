.. _aggregation:

Aggregation
===========

Several scores for the same thing are combined into one by taking their mean.

.. _algo-aggregate:

To *aggregate* a list of scores:

#. If the list is empty, return failure.
#. Let sum be the sum of the items in the list.
#. Let count be the number of items in the list.
#. Return sum ÷ count, rounded.

The result of this algorithm is a C3L score. A program MUST NOT present an aggregate as a C3L score with a fractional part: there is no ``273.5/350``.

The mean MUST be rounded once, after the division. A program SHOULD aggregate the original scores, because an aggregate of aggregates can differ from the aggregate of the scores behind them.

.. admonition:: Example
   :name: example-aggregation

   The mean of 267 and 280 is 273.5, which lands exactly on a half and goes up: the aggregate is :check:`274 <aggregate([267, 280])>`.

   The mean of 70 and 71 is 70.5, so the aggregate is :check:`71 <aggregate([70, 71])>`. One :check:`Poor <band(70)>` score and one :check:`Fair <band(71)>` score aggregate to :check:`Fair <band(aggregate([70, 71]))>`.

   The mean of 267, 300 and 141 is exactly :check:`236 <aggregate([267, 300, 141])>`.

   .. doctest::

      >>> print(aggregate([267, 280]))
      274
      >>> print(aggregate([70, 71]))
      71
      >>> print(band(70))
      Poor
      >>> print(band(71))
      Fair
      >>> print(band(aggregate([70, 71])))
      Fair
      >>> print(aggregate([267, 300, 141]))
      236
