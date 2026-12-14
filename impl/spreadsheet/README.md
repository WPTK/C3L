# C3L as spreadsheet formulas

- `FORMULAS.md` documents the formulas for validate, band, parse, serialize, aggregate, from_scale and the
  four rounded variants. They work in Excel and LibreOffice Calc.
- `build_workbook.py` generates `c3l.xlsx`: one sheet per operation, with the vectors from
  `vectors/c3l-vectors.json` as values, the formulas, and a column that is 1 where the formula result equals
  the expected result. Standard library only. The output is deterministic and is not committed.
- `verify_workbook.py` builds the workbook, has headless LibreOffice Calc calculate it, and compares every
  computed value with the vectors.

## Run

From the repository root:

```sh
python impl/spreadsheet/build_workbook.py          # writes impl/spreadsheet/c3l.xlsx
python impl/spreadsheet/verify_workbook.py         # needs LibreOffice Calc
```

The verifier ends with `c3l spreadsheet: replayed 3339 vectors, 0 failed` and exits 1 on a mismatch. It
finds `soffice` through the environment variable `SOFFICE`, then the `PATH`. On Ubuntu the package is
`libreoffice-calc`. `scripts/test_impl_vintage.sh spreadsheet` runs both steps.

Open `c3l.xlsx` in Excel or LibreOffice and look at the `Summary` sheet: the `total` row shows the same
number of vectors and passes. The file stores no calculated values, so a spreadsheet application calculates
it on opening.

`tests/test_impl_spreadsheet.py` checks, with only pytest and the standard library, that the build is
deterministic and that every sheet has the expected rows.

## Not covered

`to_scale`, because a cell holds a binary floating-point number and the exact result is a fraction. See
`FORMULAS.md` for the `RANGE` limits of `from_scale`. The spreadsheet formulas were recalculated in
LibreOffice only; Excel was not available.
