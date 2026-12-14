.. _conformance-classes:

Conformance classes
===================

This document defines requirements for four kinds of thing.

Conforming C3L score
   A value that meets the requirements of :ref:`Valid scores <valid-scores>`.

Conforming C3L string
   A string for which the algorithm to parse a C3L score does not return failure.

Conforming C3L producer
   A program that writes scores as text. Everything it writes as a score MUST be a conforming C3L string, produced as described in :ref:`Serializing <serializing>`. If it offers input controls, they MUST meet the requirements of :ref:`Input methods <input-methods>`.

Conforming C3L processor
   A program that reads, combines or converts scores. It MUST parse as described in :ref:`Parsing <parsing>`, aggregate as described in :ref:`Aggregation <aggregation>`, and convert as described in :ref:`Conversion <conversion>` and :ref:`Rounded variants <rounded-variants>`, for each of those operations that it supports. It MUST round as defined in :ref:`Terminology <terminology>` wherever those sections say "rounded".

A program MAY implement the algorithms in this document in any way, as long as the results are the same as the results of the algorithms as written.

A reference implementation in Python, with tests for every example in this document, is in the WPTK/C3L repository on GitHub.
