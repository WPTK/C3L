% Negative control (expected to find a solution): the false claim "band(70) = 2".
include "c3l.mzn";
var 70..70: w;
constraint band(w) != 2;
solve satisfy;
