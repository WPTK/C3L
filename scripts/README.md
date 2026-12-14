# Scripts

- `ratings_stats.py` reads a ratings CSV and writes summary statistics as JSON (standard library plus `c3l`):

  ```sh
  python scripts/ratings_stats.py paper/sample-ratings.csv --sample --output paper/stats.json
  ```

- `build_ecmarkup_typst.sh <output-dir>` builds `ecmarkup/spec.emu` into `<output-dir>/ecmarkup/index.html`
  and `paper/c3l.typ` into `<output-dir>/paper/c3l.pdf`, failing on warnings. It installs nothing: it needs
  `ecmarkup` (`npm install -g ecmarkup`) and `typst` on `PATH`, or the `ECMARKUP` and `TYPST` variables set to
  the commands to run.
