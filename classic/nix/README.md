# C3L in Nix

`c3l.nix` is a set of pure functions. `test.nix` replays `vectors/c3l-vectors.json` with
`builtins.fromJSON (builtins.readFile ...)`, so this folder does not use the flat vector files. Invalid input is a
`throw`; the test catches it with `builtins.tryEval`. Nix integers are 64 bits and integer division truncates,
which equals floor for the non-negative operands used here.

Run it from the repository root (Nix 2.x with the official installer script):

    nix-instantiate --eval --strict --json classic/nix/test.nix

or `scripts/test_impl_classic.sh nix`. The evaluation throws, and the command fails, when any vector fails.

Covered: all operations: `isValid`, `validate`, `band`, `bandNumber`, `serialize`, `parse`, `aggregate`,
`fromScale` (decimal strings, as in the JSON vectors), and the four rounded variants (`halfSteps`,
`quarterSteps`, `tenths`, `hundredPoint` and the text functions `halfText`, `quarterText`, `tenText`).
`to_scale` is not implemented. The parser reads bytes, so a non-ASCII digit is rejected.
