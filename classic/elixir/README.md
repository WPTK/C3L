# C3L in Elixir

`c3l.ex` is the `C3L` module. The parser matches on a binary: `:binary.split/3` on `/`, then clauses over
`<<first, rest::binary>>` with guards on the digits. An operation that can fail returns `{:ok, value}` or
`{:error, reason}`. `vectors.exs` is a plain script with no ExUnit and no Mix project.

Run it (Elixir 1.14 or later):

    cd classic/elixir
    elixir vectors.exs ../_vectors

or `scripts/test_impl_classic.sh elixir` from the repository root.

Covered: all operations: `valid?`, `validate`, `band_number`, `band`, `serialize`, `parse`, `aggregate`,
`from_scale` (decimal places as units and places), and the four rounded variants in whole steps with their text
(`half_steps`, `quarter_steps`, `tenths`, `hundred_point`, `half_text`, `quarter_text`, `ten_text`). The vectors
that are not integers in JSON are passed as a tuple and rejected.
