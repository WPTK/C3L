% P3: parse(serialize(W)) = W for every score.
violation :- ser(W, L, A, B, C), not parse(L, A, B, C, W).
violation :- ser(W, L, A, B, C), parse(L, A, B, C, V), V != W.
% parse never returns a non-score
violation :- parse(_, _, _, _, V), not score(V).
:- not violation.
