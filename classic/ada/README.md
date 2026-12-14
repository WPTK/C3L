# C3L in Ada

`src/c3l.ads` and `src/c3l.adb` are the package. The score type is `subtype Score is Integer range 1 .. 350`, so
every operation that takes a `Score` has no invalid input left to check. Operations that start from a raw number or
text (`To_Score`, `Parse`, `From_Scale`, `Aggregate` of an empty array) raise `Invalid_Input`.

Run it (GNAT and gprbuild, tested with GNAT 13.3 on Ubuntu 24.04):

    cd classic/ada
    gprbuild -q -P c3l.gpr
    ./_build/vectors ../_vectors

or `scripts/test_impl_classic.sh ada` from the repository root.

Covered: validate (`Is_Valid`), band (`Band`, `Band_Number`), parse (`Parse`), serialize (`Serialize`),
aggregate (`Aggregate`), from_scale (`From_Scale`, with decimal places as units and places), and the four rounded
variants in whole steps with their text (`Half_Steps`, `Quarter_Steps`, `Tenths`, `Hundred_Point`, `Half_Text`,
`Quarter_Text`, `Ten_Text`).

Not representable: an input that is not an integer (JSON `267.5`, `"267"`, `null`, `true`, `[]`, `{}`) cannot be
written as a `Score` or an integer, so the runner counts those vectors as "not representable" and does not replay
them. The type system rejects them at compile time.
