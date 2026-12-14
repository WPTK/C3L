# Turing machine for the band

A single-tape, deterministic Turing machine that reads a decimal score and halts with the band number.

## Machine

- Input: the score in decimal, one digit per cell, written from cell 0, head on cell 0. The rest of the tape is blank (`_`).
- Output: it halts in the state `accept` with the band number, as the decimal digit 1 to 5, under the head
  (1 Poor, 2 Fair, 3 Average, 4 Good, 5 Excellent).
- Reject: it halts in `reject`, or reaches a state with no rule for the symbol under the head, which also rejects.
  This happens for 0, anything over 350, a leading zero, an empty tape and any symbol that is not a digit.
- Unary input is not supported; only decimal.

The machine is one pass to the right. Each state remembers, up to equivalence, the value of the digits read so far, and
on the first blank it writes the band and halts. The 19 states are the minimal automaton for "decimal numeral of
1 to 350 with no leading zero", with the band of the value as the output, found by partition refinement in `generate()`.
They are generated, not typed, so the file `c3l-band.tm` is not edited by hand.

## Table format (`c3l-band.tm`)

Plain text, one item per line, `#` starts a comment, blank lines are ignored.

```
start <state>
accept <state>
reject <state>
<state> <read> -> <state> <write> <move>
```

`<read>` and `<write>` are single characters; the blank is `_`. `<move>` is `L`, `R` or `N` (stay). At most one rule
per `(state, read)` pair. The machine starts in the `start` state and stops as soon as it is in the `accept` or `reject` state.

## Check

`check.py` runs the stdlib simulator in `turing.py`, which does not know anything about C3L, on every score from 1 to 350
and compares the digit left under the head with the band from the reference implementation. It runs 20 inputs that must be
rejected, among them 0, 351, 1000, `007`, `070`, an empty tape, `-5`, `1.5`, a space inside the number and `267/350`. It
also checks that `c3l-band.tm` is what `generate()` produces now.
