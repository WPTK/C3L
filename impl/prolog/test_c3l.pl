/*  Replay the flat C3L vectors.

        swipl -q -g main -t halt impl/prolog/test_c3l.pl -- impl/_vectors

    Prints the number of vectors replayed and failed. Exit status 1 on a mismatch.
*/

:- use_module(c3l).
:- use_module(library(readutil)).
:- use_module(library(apply)).

:- dynamic total/1, failed/1.
total(0).
failed(0).

main :-
    current_prolog_flag(argv, Argv),
    % The last argument, if it is a directory. Older versions list the program name first.
    ( last(Argv, Last), exists_directory(Last) -> Dir = Last ; Dir = 'impl/_vectors' ),
    forall(member(Op, [validate, band, parse, serialize, aggregate, from_scale, rounded]),
           replay(Dir, Op)),
    total(T),
    failed(F),
    format("c3l prolog: replayed ~d vectors, ~d failed~n", [T, F]),
    ( F =:= 0 -> true ; halt(1) ).

replay(Dir, Op) :-
    atomic_list_concat([Dir, '/', Op, '.tsv'], File),
    read_file_to_string(File, Text, []),
    split_string(Text, "\n", "", Lines0),
    exclude(==(""), Lines0, Lines),
    forall(member(Line, Lines),
           (   split_string(Line, "\t", "", Fields),
               (   vector(Op, Fields)
               ->  true
               ;   format("malformed ~w line: ~w~n", [Op, Line]), halt(2)
               ))).

count(Name, Got, Want, Shown) :-
    retract(total(T0)), T is T0 + 1, assertz(total(T)),
    (   Got == Want
    ->  true
    ;   retract(failed(F0)), F is F0 + 1, assertz(failed(F)),
        format("FAIL ~w: ~w: got ~w, want ~w~n", [Name, Shown, Got, Want])
    ).

% Result of a goal as text: its output, or ERR if it fails.
result(Goal, Out, Text) :-
    (   catch(Goal, _, fail)
    ->  ( integer(Out) -> number_string(Out, Text) ; atom_string(Out, Text) )
    ;   Text = "ERR"
    ).

to_codes(String, Codes) :- string_codes(String, Codes).

hex_codes(Hex, Codes) :-
    string_codes(Hex, HexCodes),
    hex_pairs(HexCodes, Codes).

hex_pairs([], []).
hex_pairs([H, L|Rest], [C|Cs]) :-
    code_type(H, xdigit(HV)),
    code_type(L, xdigit(LV)),
    C is HV*16 + LV,
    hex_pairs(Rest, Cs).

% The aggregate list is the JSON text of each value joined by commas.
json_list(String, Scores) :-
    String \== "",
    split_string(String, ",", "", Parts),
    maplist([P, S]>>( string_codes(P, Cs), c3l:json_score(Cs, S) ), Parts, Scores).

vector(validate, [Json, Valid]) :-
    string_codes(Json, Cs),
    ( c3l:json_score(Cs, _) -> Got = "1" ; Got = "0" ),
    count(validate, Got, Valid, Json).
vector(band, [Score, Name]) :-
    number_string(W, Score),
    result(c3l:band(W, B), B, Got),
    count(band, Got, Name, Score).
vector(parse, [Hex, Want, Shown]) :-
    hex_codes(Hex, Codes),
    result(c3l:parse(Codes, S), S, Got),
    count(parse, Got, Want, Shown).
vector(serialize, [Json, Want]) :-
    string_codes(Json, Cs),
    result(( c3l:json_score(Cs, S), c3l:serialize(S, Out), string_codes(T, Out) ), T, Got),
    count(serialize, Got, Want, Json).
vector(aggregate, [List, Want]) :-
    result(( json_list(List, Scores), c3l:aggregate(Scores, S) ), S, Got),
    count(aggregate, Got, Want, List).
vector(from_scale, [Value, Max, Want]) :-
    to_codes(Value, V), to_codes(Max, M),
    result(c3l:from_scale(V, M, S), S, Got),
    format(string(Shown), "~s of ~s", [V, M]),
    count(from_scale, Got, Want, Shown).
vector(rounded, [Score, Half, Quarter, Ten, Hundred]) :-
    number_string(W, Score),
    result(c3l:half_stars(W, H), H, GH),       count('rounded.half_stars', GH, Half, W),
    result(c3l:quarter_stars(W, Q), Q, GQ),    count('rounded.quarter_stars', GQ, Quarter, W),
    result(c3l:ten_point(W, T), T, GT),        count('rounded.ten_point', GT, Ten, W),
    result(c3l:hundred_point(W, N), N, GN),    count('rounded.hundred_point', GN, Hundred, W).
