# C3L in configuration, policy and modelling languages

Each folder expresses the C3L scale (an integer score from 1 to 350, serialized as `N/350`, five
bands of 70) in one language and says what it enforces and how to run it.

| Folder | Language | Kind |
| --- | --- | --- |
| `smithy/` | Smithy | schema |
| `cue/` | CUE | full |
| `pkl/` | Pkl | full |
| `rego/` | Rego (OPA) | full |
| `linkml/` | LinkML | schema |
| `typespec/` | TypeSpec | schema |
| `nickel/` | Nickel | full |
| `kcl/` | KCL | full |
| `jsonnet/` | Jsonnet | full |
| `cel/` | CEL | expressions |
| `schematron/` | ISO Schematron | schema |
| `frictionless/` | Frictionless Table Schema | schema |

Full means validate, band, parse, serialize, aggregate and the four rounded variants, replayed over
values from `vectors/c3l-vectors.json` (`testdata.json` in each folder, written by
`scripts/vectors_for_lang.py`). Schema means constraints plus valid and invalid instances.
`scripts/check_config_languages.sh` runs every check; `.github/workflows/config-languages.yml` runs
one job per language.

Maintained by WPTK. MIT license.
