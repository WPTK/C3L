% P1: every score 1..350 is in exactly one band, and band/2 names it.
% A violation makes the program satisfiable.
violation :- score(W), #count{ B : inband(W, B) } != 1.
violation :- inband(W, B), not band(W, B).
violation :- band(W, B), not inband(W, B).
violation :- band(W, B), not bandno(B).
:- not violation.
