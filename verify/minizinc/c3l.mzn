% C3L over integers. Included by every model in this folder.
% Round half up of a/b is (2a+b) div (2b); all operands are positive.

function var int: rdiv(var int: a, var int: b) = (2*a + b) div (2*b);
function var int: band(var int: w) = (w + 69) div 70;
function var bool: in_band(var int: w, var int: b) = (70*(b-1) + 1 <= w /\ w <= 70*b);
function var int: qraw(var int: w) = rdiv(4*w, 70);
function var int: qclamp(var int: w) = max(1, min(20, qraw(w)));
function var int: back(var int: q) = max(1, rdiv(350*q, 20));
function var int: rt(var int: w) = back(qclamp(w));
function var int: from_scale(var int: s, var int: m) = max(1, rdiv(350*s, m));
function var bool: valid(var int: w) = 1 <= w /\ w <= 350;

% Serialization as a digit string (len digits, no leading zero); "/350" is constant.
function var int: dlen(var int: w) = if w < 10 then 1 elseif w < 100 then 2 else 3 endif;
% parse returns the score, or 0 when the digit string is rejected
function var int: parse(var int: len, var int: d2, var int: d1, var int: d0) =
  let { var int: lead = if len = 3 then d2 elseif len = 2 then d1 else d0 endif,
        var int: v = 100*d2 + 10*d1 + d0 }
  in if len < 1 \/ len > 3 \/ lead = 0 \/ v > 350 then 0 else v endif;

% a rounded variant round(k*W/b) lands exactly on a half
function var bool: on_half(var int: k, var int: b, var int: w) = (2*k*w) mod (2*b) = b;

function var bool: in_change_set(var int: w) =
  (71 <= w /\ w <= 78) \/ (141 <= w /\ w <= 148) \/ (211 <= w /\ w <= 218) \/ (281 <= w /\ w <= 288);
