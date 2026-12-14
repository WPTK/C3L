# C3L in ALGOL 68

`c3l.a68` is a library for Algol 68 Genie (`a68g`); `vectors.a68` includes it with `PR read "c3l.a68" PR` and
replays the vectors. Algol 68 has no exceptions, so an operation that can fail returns a `RESULT` or `SRESULT`
structure whose `ok` field is `FALSE` for invalid input. `INT` is 64 bits in Genie, which is enough for every
intermediate value.

Run it (Algol 68 Genie 3.1.2):

    cd classic/algol68
    a68g vectors.a68 -- ../_vectors

or `scripts/test_impl_classic.sh algol68` from the repository root. Genie exits with status 0 after `stop`, so the
script reads the verdict from the summary line.

Covered: validate (`is valid`), band (`band`, `band number`), parse (`parse`), serialize (`serialize`),
aggregate (`aggregate`), from_scale (`from scale`, with decimal places as units and places), and the four rounded
variants in whole steps with their text (`half steps`, `quarter steps`, `tenths`, `hundred point`, `half text`,
`quarter text`, `ten text`).

Not representable: an input that is not an integer (JSON `267.5`, `"267"`, `null`, `true`, `[]`, `{}`) cannot be
written as an `INT`, so the runner counts those vectors as "not representable" and does not replay them.
Genie prints a warning that `ORF` is an extension; the runner uses it to stop reading at the end of a string.
