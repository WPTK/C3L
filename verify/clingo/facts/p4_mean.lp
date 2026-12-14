% P4: the rounded mean of N scores (N = 1..20) is a score. The mean depends only on
% the sum S, and every S from N to 350*N is reachable, so all sums are checked.
nn(1..20).
sum(N, N..350*N) :- nn(N).
mean(N, S, (2*S+N)/(2*N)) :- sum(N, S).
violation :- mean(_, _, X), not score(X).
:- not violation.
