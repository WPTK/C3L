# C3L in REXX

`C3L.rexx` is a function package for Regina: call it as an external function whose first argument names the
operation, such as `c3l('BAND', 267)`. REXX has only strings, so every argument and result is a string and a
failed operation returns the text `ERR`. The parser uses `parse var text num '/' den`, then checks that the pieces
joined again equal the input (so no blank was stripped), that the denominator is exactly `350`, and that the
numerator is 1 to 3 digits, with no leading zero, from 1 to 350.

Run it (Regina 3.9.5):

    cd classic/rexx
    rexx vectors.rexx ../_vectors

or `scripts/test_impl_classic.sh rexx` from the repository root. Regina upper-cases the name of an external
function, so the file is `C3L.rexx` (a lower-case name is not found on a case-sensitive file system), and it finds
the file because the test runs from this folder.

Covered: all operations: `VALID`, `BAND`, `SERIALIZE`, `PARSE`, `AGGREGATE` (blank-separated list), `FROM_SCALE`
(decimal places as units and places), `HALF`, `QUARTER`, `TENTHS`, `HUNDRED` and the text functions `HALF_TEXT`,
`QUARTER_TEXT`, `TEN_TEXT`.

Notes: `VALID` takes text, so the vectors that are not integers in JSON (`267.5`, `"267"`, `null`, ...) are
replayed as their JSON text and rejected because they are not digit strings.
