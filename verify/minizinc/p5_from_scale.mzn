% P5: counterexample search. from_scale(s, m) is a score for m in 1..100000, 0 <= s <= m.
include "c3l.mzn";
var 1..100000: m;
var 0..100000: s;
constraint s <= m;
constraint not valid(from_scale(s, m));
solve satisfy;
