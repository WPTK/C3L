#!/usr/bin/env escript
%% Replays classic/_vectors/*.tsv against c3l.erl.
%% Usage: escript vectors.escript <directory with c3l.beam> <vectors directory>
%% Prints the count of vectors replayed and fails (exit status 1) on any mismatch.
-mode(compile).

main([Ebin, Dir]) ->
    true = code:add_patha(Ebin),
    Groups = [
        {"validate", fun validate/1},
        {"band", fun band_row/1},
        {"parse", fun parse/1},
        {"serialize", fun serialize/1},
        {"aggregate", fun aggregate/1},
        {"from_scale", fun from_scale/1},
        {"rounded", fun rounded/1}
    ],
    Results = [run(Name, filename:join(Dir, Name ++ ".tsv"), Fun) || {Name, Fun} <- Groups],
    Replayed = lists:sum([R || {R, _} <- Results]),
    Failed = lists:sum([F || {_, F} <- Results]),
    io:format("c3l erlang: ~b vectors replayed, ~b failed~n", [Replayed, Failed]),
    halt(case Failed of 0 -> 0; _ -> 1 end);
main(_) ->
    io:format(standard_error, "usage: vectors.escript <ebin> <vectors directory>~n", []),
    halt(2).

%% Each check returns the number of cases it replayed and the number that failed.
run(Name, Path, Fun) ->
    {ok, Data} = file:read_file(Path),
    Rows = [binary:split(Line, <<"\t">>, [global]) || Line <- binary:split(Data, <<"\n">>, [global, trim])],
    Failed = [Row || Row <- Rows, not Fun(Row)],
    [io:format("FAIL ~s: ~p~n", [Name, Row]) || Row <- lists:sublist(Failed, 10)],
    io:format("~s: ~b/~b passed~n", [Name, length(Rows) - length(Failed), length(Rows)]),
    {length(Rows), length(Failed)}.

%% A JSON value of the vectors as an Erlang term: an integer, or a tuple that is not one.
value(<<"int">>, Text) -> binary_to_integer(Text);
value(<<"other">>, Text) -> {json, Text}.

%% Does a result match the expected column? "ERR" means any error.
matches({error, _}, <<"ERR">>) -> true;
matches({ok, Value}, Expected) when is_integer(Value) -> integer_to_binary(Value) =:= Expected;
matches({ok, Value}, Expected) when is_binary(Value) -> Value =:= Expected;
matches(_, _) -> false.

validate([Kind, Text, Valid]) -> c3l:is_valid(value(Kind, Text)) =:= (Valid =:= <<"1">>).

band_row([Score, Name]) -> matches(c3l:band_name(binary_to_integer(Score)), Name).

parse([<<"x", Hex/binary>>, Expected]) -> matches(c3l:parse(binary:decode_hex(Hex)), Expected).

serialize([Kind, Text, Expected]) -> matches(c3l:serialize(value(Kind, Text)), Expected).

aggregate([Tokens, Expected]) ->
    Scores = case Tokens of
        <<"-">> -> [];
        _ -> [token(T) || T <- binary:split(Tokens, <<",">>, [global])]
    end,
    matches(c3l:aggregate(Scores), Expected).

%% A comma-separated JSON token: an integer, or a term that is not one.
token(T) ->
    try binary_to_integer(T) catch error:badarg -> {json, T} end.

from_scale([_Value, _Max, VU, VP, MU, MP, Expected]) ->
    Result = c3l:from_scale(binary_to_integer(VU), binary_to_integer(VP),
                            binary_to_integer(MU), binary_to_integer(MP)),
    matches(Result, Expected).

rounded([Score, Half, Quarter, Tenths, Hundred, HalfText, QuarterText, TenText]) ->
    W = binary_to_integer(Score),
    {ok, H} = c3l:half_steps(W),
    {ok, Q} = c3l:quarter_steps(W),
    {ok, T} = c3l:tenths(W),
    {ok, C} = c3l:hundred_point(W),
    H =:= binary_to_integer(Half) andalso Q =:= binary_to_integer(Quarter)
        andalso T =:= binary_to_integer(Tenths) andalso C =:= binary_to_integer(Hundred)
        andalso c3l:half_text(H) =:= HalfText andalso c3l:quarter_text(Q) =:= QuarterText
        andalso c3l:ten_text(T) =:= TenText.
