% C3L over integers, as an Answer Set Program.
% Round half up of a/b is (2a+b)/(2b); clingo "/" is integer division and every
% operand here is positive.

% ---- scores and bands ----
score(1..350).
bandno(1..5).
band(W, (W+69)/70) :- score(W).
% the five bands as ranges, independent of the ceil formula
inband(W, B) :- score(W), bandno(B), W >= 70*(B-1)+1, W <= 70*B.

% ---- quarter units, clamp, back conversion, round trip ----
qraw(W, (8*W+70)/140) :- score(W).
q(W, 1)  :- qraw(W, R), R < 1.
q(W, 20) :- qraw(W, R), R > 20.
q(W, R)  :- qraw(W, R), R >= 1, R <= 20.
clamped(W) :- qraw(W, R), q(W, Q), R != Q.

backraw(Q, (700*Q+20)/40) :- q(_, Q).
back(Q, X) :- backraw(Q, X), X >= 1.
back(Q, 1) :- backraw(Q, X), X < 1.
rt(W, B) :- q(W, Q), back(Q, B).
bandrt(W, (B+69)/70) :- rt(W, B).
changed(W) :- band(W, K1), bandrt(W, K2), K1 != K2.

% ---- the rounded display variants: value = round(K*W/B) ----
variant(2, 70).   % half-star
variant(4, 70).   % quarter-star
variant(10, 35).  % 10-point
variant(2, 7).    % 100-point
% exactly on a half  <=>  (2*K*W) mod (2*B) == B
onhalf(K, B, W) :- variant(K, B), score(W), (2*K*W) \ (2*B) == B.

% ---- serialization as a digit string: Len digits, no leading zero ----
% The suffix "/350" is a constant and is not modelled.
len(W, 1) :- score(W), W < 10.
len(W, 2) :- score(W), W >= 10, W < 100.
len(W, 3) :- score(W), W >= 100.
ser(W, L, W/100, (W/10)\10, W\10) :- len(W, L).
% parse of a candidate digit string (L digits; unused leading positions are 0)
digit(0..9).
cand(3, A, B, C) :- digit(A), digit(B), digit(C).
cand(2, 0, B, C) :- digit(B), digit(C).
cand(1, 0, 0, C) :- digit(C).
lead(L, A, B, C, A) :- cand(L, A, B, C), L = 3.
lead(L, A, B, C, B) :- cand(L, A, B, C), L = 2.
lead(L, A, B, C, C) :- cand(L, A, B, C), L = 1.
parse(L, A, B, C, 100*A+10*B+C) :- lead(L, A, B, C, D), D != 0, 100*A+10*B+C <= 350.
