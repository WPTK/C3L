% P6: counterexample search. A rounded variant lands exactly on a half.
include "c3l.mzn";
var 1..350: w;
array[1..4] of int: ks = [2, 4, 10, 2];
array[1..4] of int: bs = [70, 70, 35, 7];
var 1..4: v;
constraint on_half(ks[v], bs[v], w);
solve satisfy;
