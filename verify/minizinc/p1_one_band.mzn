% P1: counterexample search. Every score is in exactly one band and band() names it.
include "c3l.mzn";
var 1..350: w;
constraint not (sum(b in 1..5)(bool2int(in_band(w, b))) = 1 /\ in_band(w, band(w)) /\ 1 <= band(w) /\ band(w) <= 5);
solve satisfy;
