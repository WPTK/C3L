% P2: counterexample search. Band boundaries 70/71, 140/141, 210/211, 280/281, ends 1 and 350.
include "c3l.mzn";
array[1..10] of int: ws = [1, 70, 71, 140, 141, 210, 211, 280, 281, 350];
array[1..10] of int: bs = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5];
var 1..10: k;
constraint band(ws[k]) != bs[k];
solve satisfy;
