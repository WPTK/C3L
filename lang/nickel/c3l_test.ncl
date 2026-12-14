# Replays testdata.json, which is generated from vectors/c3l-vectors.json.
# Run: nickel eval c3l_test.ncl
# Evaluates to a record of true values, or stops with the first failing case.
let c3l = import "c3l.ncl" in
let data = import "testdata.json" in

let failed = fun c => std.record.has_field "error" c in
let accepted = fun cases => std.array.filter (fun c => !failed c) cases in
let rejected = fun cases => std.array.filter failed cases in

# True if pred holds for every case in a non-empty list. Otherwise stops with the case.
let check = fun name cases pred =>
  if std.array.length cases == 0 then
    std.fail_with "%{name}: no cases"
  else
    std.array.fold_left
      (fun ok c =>
        if pred c then ok else std.fail_with "%{name}: failed on %{std.serialize 'Json c}")
      true
      cases
in

{
  validate = check "validate" data.validate (fun c => c3l.is_valid c.input == c.valid),
  band = check "band" data.band (fun c => c3l.band c.score == c.band),
  band_rejects = c3l.band 0 == null && c3l.band 351 == null && c3l.band 267.5 == null,
  parse_accepts = check "parse accepts" (accepted data.parse) (fun c => c3l.parse c.input == c.score),
  parse_rejects = check "parse rejects" (rejected data.parse) (fun c => c3l.parse c.input == null),
  serialize_accepts =
    check "serialize accepts" (accepted data.serialize) (fun c => c3l.serialize c.score == c.text),
  serialize_rejects =
    check "serialize rejects" (rejected data.serialize) (fun c => c3l.serialize c.score == null),
  aggregate_accepts =
    check "aggregate accepts" (accepted data.aggregate) (fun c => c3l.aggregate c.scores == c.score),
  aggregate_rejects =
    check "aggregate rejects" (rejected data.aggregate) (fun c => c3l.aggregate c.scores == null),
  rounded =
    check "rounded" data.rounded
      (fun c =>
        c3l.half_stars c.score == c.half_stars
        && c3l.quarter_stars c.score == c.quarter_stars
        && c3l.ten_point c.score == c.ten_point
        && c3l.hundred_point c.score == c.hundred_point),
}
