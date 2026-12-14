.. _serialization:

Serialization
=============

A C3L score is written as text in the form ``267/350``: the score, a slash, and 350.

.. _serializing:

Serializing
-----------

.. _algo-serialize:

To *serialize a C3L score* W:

#. Let digits be W in base ten, using ASCII digits, with no leading zeros, no sign and no decimal point.
#. Return the concatenation of digits, U+002F (/), and ``350``.

A program that writes C3L scores as text MUST produce exactly this output. It MUST NOT add spaces, pad the number with zeros, or use any denominator other than 350.

.. _parsing:

Parsing
-------

.. _algo-parse:

To *parse a C3L score* from a string input:

#. If input does not contain exactly one U+002F (/) code point, return failure.
#. Let numerator be the part of input before the U+002F (/), and let denominator be the part after it.
#. If denominator is not exactly ``350``, return failure.
#. If numerator is the empty string, or contains a code point that is not an ASCII digit, return failure.
#. If the first code point of numerator is U+0030 (0), return failure.
#. If numerator is more than three code points long, return failure.
#. Let value be numerator interpreted as a base-ten integer.
#. If value is greater than 350, return failure.
#. Return value.

A parser MUST return failure for every string that this algorithm fails on. It MUST NOT trim whitespace, accept other digits, or repair the input in any other way.

.. note::

   The check for a leading U+0030 (0) rejects both ``0/350`` and numbers with leading zeros such as ``0267/350``. Because the denominator has to match ``350`` exactly, ``267/5``, ``267/0350`` and ``267/350.0`` all fail.

.. admonition:: Example
   :name: example-parsing

   .. list-table:: Parsing examples
      :name: parsing-table
      :header-rows: 1

      * - Input
        - Result
        - Why
      * - ``267/350``
        - :check:`267 <parse('267/350')>`
        - 
      * - ``1/350``
        - :check:`1 <parse('1/350')>`
        - 
      * - ``350/350``
        - :check:`350 <parse('350/350')>`
        - 
      * - ``0/350``
        - :check:`failure <parse_result('0/350')>`
        - 0 is not a score
      * - ``0267/350``
        - :check:`failure <parse_result('0267/350')>`
        - Leading zero
      * - ``351/350``
        - :check:`failure <parse_result('351/350')>`
        - Greater than 350
      * - ``267/100``
        - :check:`failure <parse_result('267/100')>`
        - Denominator is not 350
      * - ``267``
        - :check:`failure <parse_result('267')>`
        - No slash
      * - ``267 / 350``
        - :check:`failure <parse_result('267 / 350')>`
        - Spaces
      * - ``267.0/350``
        - :check:`failure <parse_result('267.0/350')>`
        - Decimal point

   .. doctest::

      >>> print(parse('267/350'))
      267
      >>> print(parse('1/350'))
      1
      >>> print(parse('350/350'))
      350
      >>> print(parse_result('0/350'))
      failure
      >>> print(parse_result('0267/350'))
      failure
      >>> print(parse_result('351/350'))
      failure
      >>> print(parse_result('267/100'))
      failure
      >>> print(parse_result('267'))
      failure
      >>> print(parse_result('267 / 350'))
      failure
      >>> print(parse_result('267.0/350'))
      failure

.. _grammar:

Grammar
-------

*This section is non-normative.*

The grammar below, in the ABNF of RFC 5234, describes the same strings as the parsing algorithm. It matches exactly the :check:`350 <MAX_SCORE>` strings from ``1/350`` to ``350/350``, and no other string. It uses only numeric character values, so letter case plays no part. DIGIT is the core rule of RFC 5234 appendix B.1: ``%x30-39``.

.. code-block:: abnf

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

If the grammar and the algorithm ever disagree, the algorithm is the definition. A standalone copy of the grammar is ``grammar/c3l.abnf`` in the repository, and a test checks that it is identical to the block above.
