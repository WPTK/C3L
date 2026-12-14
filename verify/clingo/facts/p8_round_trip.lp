% P8: the round trip is a score; the band changes exactly for 71-78, 141-148, 211-218,
% 281-288, always to the band below; and there are exactly 32 such scores.
exp(S..S+7) :- S = (71; 141; 211; 281).
violation :- rt(_, B), not score(B).
violation :- changed(W), not exp(W).
violation :- exp(W), not changed(W).
violation :- changed(W), band(W, K1), bandrt(W, K2), K2 != K1 - 1.
violation :- #count{ W : changed(W) } != 32.
:- not violation.
