% P4: counterexample search. The rounded mean of n scores (n = 1..20) is a score.
% The mean depends only on the sum s, which ranges over n..350n.
include "c3l.mzn";
var 1..20: n;
var 1..7000: s;
constraint n <= s /\ s <= 350*n;
constraint not valid(rdiv(s, n));
solve satisfy;
