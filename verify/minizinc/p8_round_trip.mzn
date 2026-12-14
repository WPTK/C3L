% P8: counterexample search. The round trip is a score, the band changes exactly on the
% 32-score change set, and a change always goes to the band below.
include "c3l.mzn";
var 1..350: w;
constraint not valid(rt(w))
  \/ ((band(rt(w)) != band(w)) != in_change_set(w))
  \/ (band(rt(w)) != band(w) /\ band(rt(w)) != band(w) - 1);
solve satisfy;
