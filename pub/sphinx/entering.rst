.. _entering:

Entering a score
================

.. _input-methods:

Input methods
-------------

A rater can enter a score in three ways:

Number input
   The rater types the score as a number.

Slider
   The rater drags a control along a track that runs from 1 to 350.

Incremental selector
   The rater moves the score up or down in fixed steps, for example with plus and minus buttons.

Whichever method is used, the value that an input control hands on MUST be a C3L score as defined in :ref:`Valid scores <valid-scores>`. In particular:

* A number input MUST NOT accept 0, a number greater than 350, a negative number, or a number with a fractional part. It MUST NOT quietly change such an entry into a valid score; the rater has to correct it.
* A slider MUST have a lowest position of 1, a highest position of 350, and a step of 1.
* An incremental selector MUST move in whole-number steps, MUST NOT go below 1 and MUST NOT go above 350.

An input control SHOULD show the band of the current score, and MAY show the five bands as labeled segments of the track.

.. _quiz:

The quiz
--------

*This section is non-normative.*

The original proposal offers five questions to help a rater settle on a score:

#. *Story development.* Did the plot unfold gracefully or trip over itself?
#. *Character depth.* Were they cardboard cutouts or oddly relatable human beings?
#. *Pacing.* Was it a sprint, a marathon, or a belly-crawl over glass?
#. *Originality.* Did this break new ground, or was it a pile of tropes?
#. *Overall enjoyment.* Would you repeat it voluntarily or under duress?

The questions have no point weights, and no calculation turns the answers into a score. They are there to make the rater think. The score is still whatever the rater says it is.
