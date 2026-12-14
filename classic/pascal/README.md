# C3L in Free Pascal

`c3l.pas` is a unit with the subrange type `TScore = 1..350`. An operation that takes a `TScore` has no invalid
input left to check. Operations that start from a raw number or text (`ToScore`, `Parse`, `FromScale`, `Aggregate`
of an empty array) raise `EInvalidInput`.

Run it (Free Pascal 3.2.2):

    cd classic/pascal
    mkdir -p _build
    fpc -Mobjfpc -Sh -Fu. -FU_build -FE_build -ovectors vectors.pas
    ./_build/vectors ../_vectors

or `scripts/test_impl_classic.sh pascal` from the repository root.

Covered: validate (`IsValid`), band (`BandName`, `BandNumber`), parse (`Parse`), serialize (`Serialize`),
aggregate (`Aggregate`), from_scale (`FromScale`, with decimal places as units and places), and the four rounded
variants in whole steps with their text (`HalfSteps`, `QuarterSteps`, `Tenths`, `HundredPoint`, `HalfText`,
`QuarterText`, `TenText`).

Not representable: an input that is not an integer (JSON `267.5`, `"267"`, `null`, `true`, `[]`, `{}`) cannot be
written as a `TScore` or an integer, so the runner counts those vectors as "not representable" and does not replay
them.
