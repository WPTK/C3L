# Replays testdata.json, which is generated from vectors/c3l-vectors.json.
# Run: kcl run c3l.k c3l_check.k
# An assertion that fails stops the run with a non-zero exit status.
import json
import file

_data = json.decode(file.read("testdata.json"))

_failed = lambda c: any -> bool {
    "error" in c
}

_accepted = lambda cases: [any] -> [any] {
    [c for c in cases if not _failed(c)]
}

_rejected = lambda cases: [any] -> [any] {
    [c for c in cases if _failed(c)]
}

assert len(_data.validate) > 0
assert all c in _data.validate {
    is_valid(c.input) == c.valid
}, "validate"

assert len(_data.band) > 0
assert all c in _data.band {
    band_of(c.score) == c.band
}, "band"
assert band_of(0) == None and band_of(351) == None and band_of(267.5) == None, "band rejects"

_parse_ok = _accepted(_data.parse)
assert len(_parse_ok) > 0
assert all c in _parse_ok {
    parse(c.input) == c.score
}, "parse accepts"
_parse_bad = _rejected(_data.parse)
assert len(_parse_bad) > 0
assert all c in _parse_bad {
    parse(c.input) == None
}, "parse rejects"

_serialize_ok = _accepted(_data.serialize)
assert len(_serialize_ok) > 0
assert all c in _serialize_ok {
    serialize(c.score) == c.text
}, "serialize accepts"
_serialize_bad = _rejected(_data.serialize)
assert len(_serialize_bad) > 0
assert all c in _serialize_bad {
    serialize(c.score) == None
}, "serialize rejects"

_aggregate_ok = _accepted(_data.aggregate)
assert len(_aggregate_ok) > 0
assert all c in _aggregate_ok {
    aggregate(c.scores) == c.score
}, "aggregate accepts"
_aggregate_bad = _rejected(_data.aggregate)
assert len(_aggregate_bad) > 0
assert all c in _aggregate_bad {
    aggregate(c.scores) == None
}, "aggregate rejects"

assert len(_data.rounded) > 0
assert all c in _data.rounded {
    half_stars(c.score) == c.half_stars and quarter_stars(c.score) == c.quarter_stars and ten_point(c.score) == c.ten_point and hundred_point(c.score) == c.hundred_point
}, "rounded"

checked = "ok"
