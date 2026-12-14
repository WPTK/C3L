% P7: counterexample search. The clamp changes the result exactly for scores 1..8,
% and units are in 1..20.
include "c3l.mzn";
var 1..350: w;
constraint ((qclamp(w) != qraw(w)) != (w <= 8)) \/ qclamp(w) < 1 \/ qclamp(w) > 20 \/ qraw(w) > 20;
solve satisfy;
