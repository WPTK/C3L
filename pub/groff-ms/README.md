# groff ms

`c3l.ms` is the specification as a paper in the groff `ms` macros, with tables in `tbl`. The source is
ASCII: other characters are named (`\[mu]`, `\[di]`, `\[~=]`).

```sh
groff -t -ms -ww -Tpdf c3l.ms > c3l.pdf
groff -t -ms -ww -Tutf8 -P-cbou c3l.ms > c3l.txt
```

`-t` runs `tbl`; `-ww` turns on every warning. Neither command prints anything to stderr. The build
script fails if one does. Tested with groff 1.23.0. The title page has no date (`.ND ""`).

Computed values need a marker that prints nothing. A value stands on a line of its own, joined to
the text around it by `\c`, followed by a comment with the expression:

```
Exact halves go up: 262.5 rounds to \c
263\c\"CHK round_half_up('262.5')
, and 2.5 rounds to ...
```

`tests/test_publishing_numbers.py` evaluates each expression.
