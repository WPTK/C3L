// Replays testdata.json, which is generated from vectors/c3l-vectors.json.
// Run: jsonnet c3l_test.jsonnet
// Evaluates to {ok: true}, or stops at the first failing assertion.
local c3l = import 'c3l.libsonnet';
local data = import 'testdata.json';

local failed(c) = std.objectHas(c, 'error');
local accepted(cases) = [c for c in cases if !failed(c)];
local rejected(cases) = [c for c in cases if failed(c)];

// True if pred holds for every case of a non-empty list.
local check(cases, pred) = std.length(cases) > 0 && std.all([pred(c) for c in cases]);

assert check(data.validate, function(c) c3l.isValid(c.input) == c.valid) : 'validate';
assert check(data.band, function(c) c3l.band(c.score) == c.band) : 'band';
assert c3l.band(0) == null && c3l.band(351) == null && c3l.band(267.5) == null : 'band rejects';
assert check(accepted(data.parse), function(c) c3l.parse(c.input) == c.score) : 'parse accepts';
assert check(rejected(data.parse), function(c) c3l.parse(c.input) == null) : 'parse rejects';
assert check(accepted(data.serialize), function(c) c3l.serialize(c.score) == c.text) : 'serialize accepts';
assert check(rejected(data.serialize), function(c) c3l.serialize(c.score) == null) : 'serialize rejects';
assert check(accepted(data.aggregate), function(c) c3l.aggregate(c.scores) == c.score) : 'aggregate accepts';
assert check(rejected(data.aggregate), function(c) c3l.aggregate(c.scores) == null) : 'aggregate rejects';
assert check(
  data.rounded,
  function(c)
    c3l.halfStars(c.score) == c.half_stars
    && c3l.quarterStars(c.score) == c.quarter_stars
    && c3l.tenPoint(c.score) == c.ten_point
    && c3l.hundredPoint(c.score) == c.hundred_point
) : 'rounded';

{ ok: true }
