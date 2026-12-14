# C3L in Verilog

`c3l.v` is the combinational module `c3l_scale`. From a 9-bit `score` it gives `valid` (1 to 350), `band`
(3 bits, 1 to 5, 0 when invalid) and `quarter` (5 bits, quarter-star steps 1 to 20, 0 when invalid). The
quarter-star step is `(4 * score + 35) / 70`, which is `round_half_up(4 * score / 70)` in integer arithmetic,
clamped to 1..20. It is checked in simulation; the integer division by a constant is not synthesized or timed here.

`c3l_tb.v` applies all 512 input values, compares each result with a model written as plain integer arithmetic,
calls `$fatal` on a mismatch, and prints one `DUMP` line per input. `../hw_check.py` then compares that dump with
`band.tsv`, `rounded.tsv` and the integer cases of `validate.tsv`.

Run it (Icarus Verilog 12 and Python 3):

    cd classic/verilog
    mkdir -p _build
    iverilog -g2012 -Wall -o _build/c3l_tb c3l.v c3l_tb.v
    vvp -n _build/c3l_tb > _build/dump.txt
    python3 ../hw_check.py _build/dump.txt ../_vectors

or `scripts/test_impl_classic.sh verilog`.

Not included: parse, serialize, aggregate, from_scale, and the half-star, 10-point and 100-point variants.
Validate cases whose input does not fit in 9 bits or is not an integer are counted as not representable.
