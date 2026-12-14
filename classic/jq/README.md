# C3L in jq

`c3l.jq` is a jq library. `test.jq` includes it and replays `vectors/c3l-vectors.json`, which jq reads natively, so
this folder does not use the flat vector files. Invalid input stops a filter with `error()`; wrap a call in `try`.
jq numbers are doubles; every value here is an integer far below 2^53, so the arithmetic is exact.

Run it from the repository root (jq 1.7 or later):

    jq -n -r -e -L classic/jq --slurpfile v vectors/c3l-vectors.json -f classic/jq/test.jq

or `scripts/test_impl_classic.sh jq`. The exit status is 1 when any vector fails.

Covered: all operations: `is_valid`, `validate`, `band`, `band_number`, `serialize`, `parse`, `aggregate`,
`from_scale` (decimal strings, as in the JSON vectors), and the four rounded variants (`half_steps`,
`quarter_steps`, `tenths`, `hundred_point` and the text functions `half_text`, `quarter_text`, `ten_text`).
`to_scale` is not implemented. The strict parser compares code points, because a jq regular expression `$` also
matches before a trailing newline.
