# The parser as an automaton

`c3l-parser.dot` is the strict parser as a deterministic finite automaton: states for the
first, second and third digit, the slash, each denominator digit, and one accepting state.
A missing edge means reject. The first digit decides what may follow, which holds the
numerator to 1 through 350 with no leading zero.

- `generate.py`: writes the DOT file (`--check` compares).
- `walk.py`: loads the DOT file, not the generator, and runs strings through it. It runs
  every parse vector. With `--exhaustive` it also compares the automaton with `c3l.parse`
  on every string of up to 5 characters over the digits and the slash, and on all 350 valid
  serializations.

Render: `dot -Tsvg media/fsm/c3l-parser.dot -o c3l-parser.svg`.

The comparison is exhaustive up to length 5 and for the valid strings, not for all strings.
The label `0-9` is the ten ASCII digits, so full-width and other Unicode digits are rejected.
