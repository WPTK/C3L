% Counts the scores whose round trip changes band. Expected output: changed = 32.
% If the count were not 32 the model would be unsatisfiable and print no result.
include "c3l.mzn";
var int: n = sum(w in 1..350)(bool2int(band(rt(w)) != band(w)));
constraint n = 32;
output ["changed = ", show(n), "\n"];
solve satisfy;
