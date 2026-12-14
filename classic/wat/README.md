# C3L in WebAssembly text

`c3l.wat` is a module of integer functions. `gen_wast.py` turns the flat vectors into a WebAssembly script that
embeds the assembled `c3l.wasm`, so the binary that `wat2wasm` produced is the one tested.

Run it (wabt 1.0.34 or later, and Python 3):

    cd classic/wat
    mkdir -p _build
    wat2wasm c3l.wat -o _build/c3l.wasm
    wasm-validate _build/c3l.wasm
    python3 gen_wast.py _build/c3l.wasm ../_vectors _build/c3l.wast
    wast2json _build/c3l.wast -o _build/c3l.json
    spectest-interp _build/c3l.json

or `scripts/test_impl_classic.sh wat`. The last line is `N/N tests passed.`, and the command fails on any mismatch.

Exports, all with `i32` arguments except `from_scale`, and `-1` for an invalid input:

| Function | Result |
| --- | --- |
| `valid(x)` | 1 if `x` is from 1 to 350, else 0 |
| `band(w)` | 1 (Poor) to 5 (Excellent) |
| `half_steps(w)`, `quarter_steps(w)`, `tenths(w)`, `hundred_point(w)` | the four rounded variants in whole steps |
| `mean2(a, b)` | mean of two scores, rounded half up |
| `from_scale(s, m)` | `i64` integer value on an integer scale: `max(1, round_half_up(350 s / m))` |

Not included, and so not replayed: parsing and serializing text (WebAssembly has no strings); an aggregate of more
or fewer than two scores; `from_scale` with decimal places; and validate cases whose input is not an integer. The
generator prints how many cases it left out of each group.
