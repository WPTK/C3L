# C3L in Erlang

`c3l.erl` is the module. The parser matches on a binary: `binary:split` on `/`, then clauses over
`<<First, Rest/binary>>` with guards on the digits. An operation that can fail returns `{ok, Value}` or
`{error, Reason}`. `band/1` of the other languages is `band_name/1` here, because `band` is an Erlang operator.

Run it (Erlang/OTP 25 or later; `binary:decode_hex/1` needs OTP 24):

    cd classic/erlang
    mkdir -p _build
    erlc -Wall -o _build c3l.erl
    escript vectors.escript _build ../_vectors

or `scripts/test_impl_classic.sh erlang` from the repository root.

Covered: all operations: `is_valid`, `validate`, `band_number`, `band_name`, `serialize`, `parse`, `aggregate`,
`from_scale` (decimal places as units and places), and the four rounded variants in whole steps with their text
(`half_steps`, `quarter_steps`, `tenths`, `hundred_point`, `half_text`, `quarter_text`, `ten_text`). The vectors
that are not integers in JSON are passed as a tuple and rejected.
