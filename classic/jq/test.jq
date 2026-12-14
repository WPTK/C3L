# Replays every case of vectors/c3l-vectors.json (except to_scale) against c3l.jq.
# Run from the repository root:
#   jq -n -r -e -L classic/jq --slurpfile v vectors/c3l-vectors.json -f classic/jq/test.jq
include "c3l";

# [] when the filter errors, [result] when it succeeds.
def attempt(f): [try f];

def check($name; $cases; f):
  [ $cases[]
    | . as $case
    | attempt($case | f) as $got
    | select(
        if $case.error then ($got | length) != 0
        else ($got | length) != 1 or $got[0] != $case.expect
        end
      )
    | "FAIL \($name): \($case | tojson) got \($got | tojson)" ] as $failures
  | {name: $name, replayed: ($cases | length), failures: $failures};

$v[0] as $d
| [
    check("validate"; [$d.validate[] | .expect = .valid]; .input | is_valid),
    check("band"; [$d.band[] | .expect = .band]; .score | band),
    check("parse"; [$d.parse[] | .expect = .score]; .input | parse),
    check("serialize"; [$d.serialize[] | .expect = .text]; .score | serialize),
    check("aggregate"; [$d.aggregate[] | .expect = .score]; .scores | aggregate),
    check("from_scale"; [$d.from_scale[] | .expect = .score]; from_scale(.value; .max)),
    check("half_stars"; [$d.rounded[] | .expect = .half_stars]; .score | half_steps | half_text),
    check("quarter_stars"; [$d.rounded[] | .expect = .quarter_stars]; .score | quarter_steps | quarter_text),
    check("ten_point"; [$d.rounded[] | .expect = .ten_point]; .score | tenths | ten_text),
    check("hundred_point"; [$d.rounded[] | .expect = .hundred_point]; .score | hundred_point | tostring)
  ] as $groups
| ($groups | map(.failures[])) as $failures
| ($groups | map(.replayed) | add) as $total
| ($groups[] | "\(.name): \(.replayed - (.failures | length))/\(.replayed) passed"),
  ($failures[:20][]),
  "c3l jq: \($total) vectors replayed, \($failures | length) failed",
  ($failures | length == 0)
