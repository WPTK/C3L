# Ecmarkup edition

`spec.emu` is the C3L specification written in
[Ecmarkup](https://tc39.es/ecmarkup/), the format of the ECMAScript language specification. It carries
the same requirements as the Bikeshed edition in `../spec/c3l.bs`, with the algorithms written as typed
abstract operations.

Build it (needs Node.js; the generated HTML is not committed):

```sh
npm install --prefix /tmp/ecmarkup-tool ecmarkup
node /tmp/ecmarkup-tool/node_modules/ecmarkup/bin/ecmarkup.js --strict --lint-spec \
  --assets external --assets-dir /tmp/ecmarkup-out/assets \
  ecmarkup/spec.emu /tmp/ecmarkup-out/index.html
```

or, to build both this document and the paper, `scripts/build_ecmarkup_typst.sh <output-dir>`.

Every computed number in `spec.emu` sits in `<span data-check="EXPRESSION">TEXT</span>`.
`tests/test_ecmarkup_typst_numbers.py` evaluates each expression against the Python reference
implementation and compares the result with `TEXT`.
