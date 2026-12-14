.. _terminology:

Terminology
===========

A *C3L score* (or just *score*) is an integer from 1 to 350, both inclusive. The section :ref:`Valid scores <valid-scores>` states the requirements.

A *band* is one of the five named ranges of scores defined in :ref:`Bands <bands>`.

A *rater* is the person or program that assigns a score to something.

A *reference scale* is any other rating scale that runs from 0 to a maximum greater than 0. The maximum is called M, and a value on the scale is called S. The 5-star scale is a reference scale with a maximum of 5. A value on a reference scale is not a C3L score: it can be 0 and it can have decimals.

To *round* a number x is to take the largest integer that is less than or equal to x + 0.5. Exact halves go up: 262.5 rounds to :check:`263 <round_half_up('262.5')>`, and 2.5 rounds to :check:`3 <round_half_up('2.5')>`. Every use of "round" in this document has this meaning.

.. note::

   Many programming languages round exact halves to the nearest even integer by default, which turns 262.5 into 262. That is not rounding as defined here.

The terms string, code point, ASCII digit and list are used as defined in the WHATWG Infra Standard. The key words MUST, MUST NOT, SHOULD and MAY in the normative sections of this document are to be interpreted as described in RFC 2119 and RFC 8174 when, and only when, they appear in all capitals. Sections marked non-normative, notes and examples contain no requirements.
