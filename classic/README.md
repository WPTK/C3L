# Classic implementations of C3L

C3L is a rating scale with 350 points (`spec/c3l.bs`). Each folder here implements it in one language, with a
test runner that replays the shared vectors and prints how many it replayed.

| Folder | Language and tool | Operations |
| --- | --- | --- |
| `ada/` | Ada 2012, GNAT and gprbuild | all |
| `pascal/` | Free Pascal | all |
| `algol68/` | ALGOL 68, Algol 68 Genie (`a68g`) | all |
| `rexx/` | REXX, Regina | all |
| `erlang/` | Erlang, `erlc` and `escript` | all |
| `elixir/` | Elixir, plain script | all |
| `jq/` | jq | all |
| `nix/` | Nix, `nix-instantiate` | all |
| `wat/` | WebAssembly text, wabt | integer operations only |
| `nasm/` | x86-64 assembly, NASM, with a C driver | integer operations only |
| `vhdl/` | VHDL, GHDL | band and quarter-star steps |
| `verilog/` | Verilog, Icarus Verilog | band and quarter-star steps |

"All" means validate, band, parse, serialize, aggregate, from_scale and the four rounded variants.
`to_scale` is not implemented in any of them. Every rounding is round half up in integer arithmetic,
`floor((2a + b) / (2b))` for `a / b`, never floating point.

Most of these languages cannot read JSON. `scripts/vectors_flat_classic.py` writes tab-separated copies of
`vectors/c3l-vectors.json` to `_vectors/` (see `_vectors/README.md`); `jq/` and `nix/` read the JSON directly.
`scripts/test_impl_classic.sh <language>` builds and tests one folder, and
`.github/workflows/impl-classic.yml` runs one job per language. Build outputs go to `_build/` folders, which git
ignores.

`hw_check.py` compares the dump of a VHDL or Verilog testbench with the vectors.

Part of the C3L project by WPTK. MIT license.
