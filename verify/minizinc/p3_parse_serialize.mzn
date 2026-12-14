% P3: counterexample search. parse(serialize(w)) = w.
include "c3l.mzn";
var 1..350: w;
constraint parse(dlen(w), w div 100, (w div 10) mod 10, w mod 10) != w;
solve satisfy;
