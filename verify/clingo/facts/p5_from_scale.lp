% P5: from_scale(S, M) = max(1, round(350*S/M)) is a score for M = 1..100 and S = 0..M.
mm(1..100).
sv(M, 0..M) :- mm(M).
raw(S, M, (700*S+M)/(2*M)) :- sv(M, S).
fs(S, M, X) :- raw(S, M, X), X >= 1.
fs(S, M, 1) :- raw(S, M, X), X < 1.
violation :- fs(_, _, X), not score(X).
violation :- sv(M, S), not fs(S, M, _).
:- not violation.
