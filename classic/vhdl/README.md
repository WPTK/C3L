# C3L in VHDL

`c3l.vhd` is the combinational entity `c3l_scale`. From a 9-bit `score` it gives `valid` (1 to 350), `band`
(3 bits, 1 to 5, 0 when invalid) and `quarter` (5 bits, quarter-star steps 1 to 20, 0 when invalid). The
quarter-star step is `(4 * score + 35) / 70`, which is `round_half_up(4 * score / 70)` in integer arithmetic,
clamped to 1..20. It is checked in simulation; the integer division by a constant is not synthesized or timed here.

`c3l_tb.vhd` applies all 512 input values, compares each result with a model written as plain integer arithmetic,
fails on a mismatch, and prints one `DUMP` line per input. `../hw_check.py` then compares that dump with
`band.tsv`, `rounded.tsv` and the integer cases of `validate.tsv`.

Run it (GHDL 4.1, VHDL-2008 and Python 3):

    cd classic/vhdl
    mkdir -p _build
    ghdl -a --std=08 --workdir=_build c3l.vhd c3l_tb.vhd
    ghdl -e --std=08 --workdir=_build c3l_tb
    ghdl -r --std=08 --workdir=_build c3l_tb > _build/dump.txt
    python3 ../hw_check.py _build/dump.txt ../_vectors

or `scripts/test_impl_classic.sh vhdl`.

Not included: parse, serialize, aggregate, from_scale, and the half-star, 10-point and 100-point variants.
Validate cases whose input does not fit in 9 bits or is not an integer are counted as not representable.
