% P7: the quarter-star clamp changes the result exactly for scores 1..8; units are 1..20.
violation :- clamped(W), W > 8.
violation :- score(W), W <= 8, not clamped(W).
violation :- q(_, Q), Q < 1.
violation :- q(_, Q), Q > 20.
violation :- qraw(_, R), R > 20.
:- not violation.
