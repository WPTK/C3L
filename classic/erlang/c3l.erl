%% C3L, the 350-point rating scale, as an Erlang module.
%%
%% Every rounding is round half up in integer arithmetic:
%% round_half_up(A/B) = (2A + B) div (2B). An operation that can fail returns
%% {ok, Value} or {error, Reason}; it never throws.
-module(c3l).

-export([bands/0, rhu/2, is_valid/1, validate/1, band_number/1, band_name/1, serialize/1,
         parse/1, aggregate/1, from_scale/4, half_steps/1, quarter_steps/1, tenths/1,
         hundred_point/1, half_text/1, quarter_text/1, ten_text/1]).

-define(MIN, 1).
-define(MAX, 350).

bands() -> [<<"Poor">>, <<"Fair">>, <<"Average">>, <<"Good">>, <<"Excellent">>].

%% Round half up of A/B for A >= 0 and B > 0.
rhu(A, B) -> (2 * A + B) div (2 * B).

is_valid(X) -> is_integer(X) andalso X >= ?MIN andalso X =< ?MAX.

validate(X) ->
    case is_valid(X) of
        true -> {ok, X};
        false -> {error, not_a_score}
    end.

%% Band number 1 (Poor) to 5 (Excellent): ceil(W / 70).
band_number(W) ->
    case validate(W) of
        {ok, V} -> {ok, (V + 69) div 70};
        Error -> Error
    end.

band_name(W) ->
    case band_number(W) of
        {ok, N} -> {ok, lists:nth(N, bands())};
        Error -> Error
    end.

serialize(W) ->
    case validate(W) of
        {ok, V} -> {ok, <<(integer_to_binary(V))/binary, "/350">>};
        Error -> Error
    end.

%% Strict parser over a binary: one "/", denominator exactly "350", numerator of 1 to 3
%% ASCII digits without a leading zero, 1 to 350.
parse(Text) when is_binary(Text) ->
    case binary:split(Text, <<"/">>, [global]) of
        [Numerator, <<"350">>] -> numerator(Numerator);
        _ -> {error, bad_format}
    end;
parse(_) ->
    {error, not_a_string}.

numerator(<<First, Rest/binary>>) when First >= $1, First =< $9 ->
    digits(Rest, First - $0, 1);
numerator(_) ->
    {error, bad_numerator}.

digits(<<>>, Value, _Count) when Value =< ?MAX -> {ok, Value};
digits(<<>>, _Value, _Count) -> {error, over_350};
digits(<<D, Rest/binary>>, Value, Count) when D >= $0, D =< $9, Count < 3 ->
    digits(Rest, Value * 10 + (D - $0), Count + 1);
digits(_, _, _) ->
    {error, bad_numerator}.

%% Mean of a non-empty list of scores, rounded half up.
aggregate([]) ->
    {error, empty};
aggregate(Scores) when is_list(Scores) ->
    case lists:all(fun is_valid/1, Scores) of
        true -> {ok, rhu(lists:sum(Scores), length(Scores))};
        false -> {error, not_a_score}
    end;
aggregate(_) ->
    {error, not_a_list}.

%% Value S = ValueUnits / 10^ValuePlaces on a scale with maximum M = MaxUnits / 10^MaxPlaces.
%% W = max(1, round_half_up(350 * S / M)), for M > 0 and 0 =< S =< M.
from_scale(ValueUnits, ValuePlaces, MaxUnits, MaxPlaces) ->
    S = ValueUnits * pow10(MaxPlaces),
    M = MaxUnits * pow10(ValuePlaces),
    if
        MaxUnits =< 0 -> {error, bad_maximum};
        ValueUnits < 0; S > M -> {error, outside_scale};
        true -> {ok, max(?MIN, rhu(?MAX * S, M))}
    end.

pow10(0) -> 1;
pow10(N) when N > 0 -> 10 * pow10(N - 1).

%% The four rounded variants, in whole steps.
half_steps(W) -> steps(W, fun(V) -> rhu(2 * V, 70) end).
quarter_steps(W) -> steps(W, fun(V) -> min(20, max(1, rhu(4 * V, 70))) end).
tenths(W) -> steps(W, fun(V) -> rhu(10 * V, 35) end).
hundred_point(W) -> steps(W, fun(V) -> rhu(2 * V, 7) end).

steps(W, Fun) ->
    case validate(W) of
        {ok, V} -> {ok, Fun(V)};
        Error -> Error
    end.

%% Steps as text: 5 half steps is "2.5", 17 quarter steps is "4.25", 76 tenths is "7.6".
half_text(N) -> text(N div 2, integer_to_binary((N rem 2) * 5)).
quarter_text(N) ->
    Fraction = (N rem 4) * 25,
    text(N div 4, <<(case Fraction < 10 of true -> <<"0">>; false -> <<>> end)/binary,
                    (integer_to_binary(Fraction))/binary>>).
ten_text(N) -> text(N div 10, integer_to_binary(N rem 10)).

text(Whole, Fraction) -> <<(integer_to_binary(Whole))/binary, ".", Fraction/binary>>.
