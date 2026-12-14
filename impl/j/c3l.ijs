NB. C3L in J. Exact integer and rational arithmetic only: x: makes extended
NB. integers, so no double-precision division can round a result.
NB.
NB. Every verb takes and returns text. A rejected input gives 'ERR'.
NB. Round half up of a/b is floor (1r2 + a % b), computed on extended integers.

NB. x rhu y : round half up of x / y, as an ordinary integer
rhu =: 4 : '". ": <. 1r2 + (x: x) % (x: y)'

NB. x div y : floor of x / y, as an ordinary integer
div =: 4 : '". ": <. (x: x) % (x: y)'

digits =: '0123456789'
alldigits =: 3 : '(0 < # y) *. */ y e. digits'

NB. validate: y is the JSON text of a value. The score, or 0 if the text is not a
NB. JSON integer from 1 to 350.
jscore =: 3 : 0
if. -. (1 <: # y) *. (3 >: # y) do. 0 return. end.
if. -. alldigits y do. 0 return. end.
if. '0' = {. y do. 0 return. end.
v =. ". y
if. v > 350 do. 0 return. end.
v
)

validate =: 3 : '": * jscore y'

bandnames =: 'Poor';'Fair';'Average';'Good';'Excellent'

NB. band: y is a score, 1 to 350, as a number
band =: 3 : '> (<: (69 + y) div 70) { bandnames'

serialize =: 3 : 0
s =. jscore y
if. s = 0 do. 'ERR' return. end.
(": s) , '/350'
)

NB. parse: y is the input as hexadecimal bytes.
parse =: 3 : 0
b =. 16 #. _2 ]\ '0123456789abcdef' i. y
if. 1 ~: +/ b = 47 do. 'ERR' return. end.
at =. b i. 47
if. 4 ~: (# b) - at do. 'ERR' return. end.
if. -. (51 53 48) -: (at + 1 2 3) { b do. 'ERR' return. end.
if. -. at e. 1 2 3 do. 'ERR' return. end.
if. 48 = {. b do. 'ERR' return. end.
nb =. at {. b
if. -. */ nb e. 48 + i. 10 do. 'ERR' return. end.
v =. 10 #. nb - 48
if. v > 350 do. 'ERR' return. end.
": v
)

NB. aggregate: y is the JSON text of each score, joined by commas.
aggregate =: 3 : 0
if. 0 = # y do. 'ERR' return. end.
s =. jscore&> <;._1 ',' , y
if. 0 e. s do. 'ERR' return. end.
": (+/ s) rhu # s
)

NB. decimal: y is a decimal string. Returns a boxed (negative flag, exact value),
NB. or an empty box if y is not a decimal.
decimal =: 3 : 0
neg =. '-' = {. y
u =. neg }. y
if. 0 = # u do. a: return. end.
if. -. */ u e. digits , '.' do. a: return. end.
if. 1 < +/ u = '.' do. a: return. end.
if. '.' e. u do.
  d =. u i. '.'
  if. (d = 0) +. (d = <: # u) do. a: return. end.
  places =. (# u) - >: d
else.
  places =. 0
end.
m =. ". (u -. '.') , 'x'
neg ; m % 10x ^ places
)

NB. from_scale: x is the value, y the maximum, both decimal strings.
NB. W = max(1, round_half_up(350 * S / M)) with 0 <= S <= M and M > 0.
from_scale =: 4 : 0
s =. decimal x
m =. decimal y
if. (s -: a:) +. (m -: a:) do. 'ERR' return. end.
'sneg sv' =. s
'mneg mv' =. m
if. mneg +. (mv <: 0) do. 'ERR' return. end.
if. sneg *. sv ~: 0 do. 'ERR' return. end.
if. sv > mv do. 'ERR' return. end.
": 1 >. <. 1r2 + 350 * sv % mv
)

NB. The four rounded variants. y is a score as a number; each result is text.
NB. fixed: x is the number of decimals, y is (whole, fraction)
fixed =: 4 : '(": 0 { y) , ''.'' , (- x) {. ((x # ''0'') , ": 1 { y)'

NB. half stars: k = round(2W / 70), shown as k / 2 with one decimal
half_stars =: 3 : 0
k =. (4 * y) rhu 140
1 fixed (k div 2) , 5 * 2 | k
)

NB. quarter stars: k = round(4W / 70), clamped to 1 .. 20, shown as k / 4 with two decimals
quarter_stars =: 3 : 0
k =. 1 >. 20 <. (4 * y) rhu 70
2 fixed (k div 4) , 25 * 4 | k
)

NB. ten point: k = round(10W / 35), shown as k / 10 with one decimal
ten_point =: 3 : 0
k =. (10 * y) rhu 35
1 fixed (k div 10) , 10 | k
)

NB. hundred point: round(W / 3.5) = round(2W / 7)
hundred_point =: 3 : '": (2 * y) rhu 7'
