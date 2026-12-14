% Negative control (expected SAT): a deliberately false claim, "the band of 70 is 2",
% must be reported as a violation. This shows the violation scheme can fire.
violation :- not band(70, 2).
:- not violation.
