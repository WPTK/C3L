# C3L in x86-64 assembly

`c3l.asm` is NASM source for the System V AMD64 ABI, with `int64_t` arguments and results. `driver.c` reads the flat
vectors, calls the assembly and prints the count. A function returns `-1` for an invalid input.

Run it (NASM 2.16 and GCC, x86-64 Linux):

    cd classic/nasm
    mkdir -p _build
    nasm -f elf64 -Wall -o _build/c3l.o c3l.asm
    gcc -O1 -Wall -Wextra -o _build/vectors driver.c _build/c3l.o
    ./_build/vectors ../_vectors

or `scripts/test_impl_classic.sh nasm`.

Functions: `c3l_valid`, `c3l_band`, `c3l_half_steps`, `c3l_quarter_steps`, `c3l_tenths`, `c3l_hundred_point`,
`c3l_aggregate` (an array of scores) and `c3l_from_scale(s, m)` for integer `s` and `m`; it needs `700 * s` below
2^63.

Not included, and so not replayed: parsing and serializing text; the text forms of the rounded variants (the
driver compares whole steps); `from_scale` with decimal places; and validate and aggregate cases whose input is not
an integer. The driver prints how many cases it left out of each group.
