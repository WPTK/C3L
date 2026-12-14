/*  C3L in SWI-Prolog. The parser is a DCG over lists of character codes.

    Every predicate fails for an input that C3L rejects; none raises an
    exception. Arithmetic is integer only: round half up of A/B is
    (2A + B) // 2B for A >= 0 and B > 0.
*/

:- module(c3l,
          [ valid_score/1,          % +Score
            json_score/2,           % +JsonCodes, -Score
            band/2,                 % +Score, -Name
            parse//1,               % -Score, as a DCG over codes
            parse/2,                % +Codes, -Score
            serialize/2,            % +Score, -Codes
            aggregate/2,            % +Scores, -Score
            from_scale/3,           % +ValueCodes, +MaxCodes, -Score
            half_stars/2,           % +Score, -Atom
            quarter_stars/2,
            ten_point/2,
            hundred_point/2
          ]).

:- set_prolog_flag(double_quotes, codes).

round_half_up(A, B, R) :-
    A >= 0,
    B > 0,
    R is (2*A + B) // (2*B).

%!  valid_score(+X) is semidet.
%   True if X is an integer from 1 to 350.
valid_score(X) :-
    integer(X),
    X >= 1,
    X =< 350.

%!  json_score(+Codes, -Score) is semidet.
%   Codes is the JSON text of a value. It is a score only if it is a JSON integer
%   from 1 to 350; 267.5, "267", null, true, [] and {} are not.
json_score(Codes, Score) :-
    phrase(json_integer(Score), Codes),
    valid_score(Score).

json_integer(N) -->
    [D], { digit(D), D =\= 0'0 },
    digits(Ds),
    { number_codes(N, [D|Ds]) }.

digits([D|Ds]) --> [D], { digit(D) }, !, digits(Ds).
digits([]) --> [].

digit(D) :- D >= 0'0, D =< 0'9.

%!  band(+Score, -Name) is semidet.
band(Score, Name) :-
    valid_score(Score),
    N is (Score + 69) // 70,
    nth1(N, [poor, fair, average, good, excellent], Lower),
    upcase_first(Lower, Name).

upcase_first(Atom, Name) :-
    atom_codes(Atom, [F|Rest]),
    U is F - 32,
    atom_codes(Name, [U|Rest]).

%!  parse(-Score)// is semidet.
%   The grammar of the serialization: one to three ASCII digits that do not
%   start with 0, the character /, and the three digits 350. Score is at most 350.
parse(Score) -->
    numerator(Score),
    "/350".

numerator(Score) -->
    [D1], { D1 >= 0'1, D1 =< 0'9 },
    ( [D2], { digit(D2) } ->
        ( [D3], { digit(D3) } -> { Ds = [D1, D2, D3] } ; { Ds = [D1, D2] } )
    ; { Ds = [D1] }
    ),
    { number_codes(Score, Ds), Score =< 350 }.

%!  parse(+Codes, -Score) is semidet.
parse(Codes, Score) :-
    is_list(Codes),
    phrase(parse(Score), Codes).

%!  serialize(+Score, -Codes) is semidet.
serialize(Score, Codes) :-
    valid_score(Score),
    number_codes(Score, Digits),
    append(Digits, "/350", Codes).

%!  aggregate(+Scores, -Score) is semidet.
%   Mean of one or more valid scores, rounded half up.
aggregate(Scores, Score) :-
    Scores = [_|_],
    maplist(valid_score, Scores),
    sum_list(Scores, Sum),
    length(Scores, N),
    round_half_up(Sum, N, Score).

%   decimal(-Negative, -Mantissa, -Places)//
%   A decimal string such as -0.25: optional minus, digits, optional . and digits.
decimal(Neg, Mantissa, Places) -->
    ( "-" -> { Neg = true } ; { Neg = false } ),
    digits1(Whole),
    ( ".", digits1(Frac) -> [] ; { Frac = [] } ),
    { append(Whole, Frac, All),
      number_codes(Mantissa, All),
      length(Frac, Places) }.

digits1([D|Ds]) --> [D], { digit(D) }, digits(Ds).

%!  from_scale(+Value, +Max, -Score) is semidet.
%   Value and Max are decimal strings as codes. W = max(1, round(350 S / M)),
%   with 0 =< S =< M and M > 0, in integers only.
from_scale(ValueCodes, MaxCodes, Score) :-
    phrase(decimal(SNeg, SM, SD), ValueCodes),
    phrase(decimal(MNeg, MM, MD), MaxCodes),
    MNeg == false,
    MM > 0,
    ( SNeg == true -> SM =:= 0 ; true ),
    Num is SM * 10^MD,
    Den is MM * 10^SD,
    Num =< Den,
    round_half_up(350 * Num, Den, W),
    Score is max(1, W).

%!  half_stars(+Score, -Text) is semidet.
half_stars(Score, Text) :-
    valid_score(Score),
    round_half_up(2 * Score, 70, K),
    fixed(K, 2, 1, Text).

quarter_stars(Score, Text) :-
    valid_score(Score),
    round_half_up(4 * Score, 70, K0),
    K is max(1, min(20, K0)),
    fixed(K, 4, 2, Text).

ten_point(Score, Text) :-
    valid_score(Score),
    round_half_up(10 * Score, 35, K),
    fixed(K, 10, 1, Text).

hundred_point(Score, Text) :-
    valid_score(Score),
    round_half_up(2 * Score, 7, K),
    atom_number(Text, K).

%   fixed(+K, +Steps, +Places, -Text): K/Steps with Places decimals, K whole.
fixed(K, Steps, Places, Text) :-
    Whole is K // Steps,
    Frac is (K mod Steps) * 10^Places // Steps,
    format(atom(Padded), '~`0t~d~*|', [Frac, Places]),
    atomic_list_concat([Whole, '.', Padded], Text).
