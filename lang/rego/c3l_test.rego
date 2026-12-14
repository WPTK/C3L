# Replays lang/rego/testdata.json, which is generated from vectors/c3l-vectors.json.
package org.wptk.c3l_test

import data.org.wptk.c3l
import rego.v1

test_validate if {
	count(data.validate) > 0
	every case in data.validate {
		c3l.is_valid(case.input) == case.valid
	}
}

test_band if {
	count(data.band) > 0
	every case in data.band {
		c3l.band(case.score) == case.band
	}
}

test_band_rejects_invalid if {
	not c3l.band(0)
	not c3l.band(351)
	not c3l.band(267.5)
}

accepted_parse := [case | some case in data.parse; not case.error]

rejected_parse := [case | some case in data.parse; case.error]

test_parse_accepts if {
	count(accepted_parse) > 0
	every case in accepted_parse {
		c3l.parse(case.input) == case.score
	}
}

test_parse_rejects if {
	count(rejected_parse) > 0
	every case in rejected_parse {
		not c3l.parse(case.input)
	}
}

accepted_serialize := [case | some case in data.serialize; not case.error]

rejected_serialize := [case | some case in data.serialize; case.error]

test_serialize_accepts if {
	count(accepted_serialize) > 0
	every case in accepted_serialize {
		c3l.serialize(case.score) == case.text
	}
}

test_serialize_rejects if {
	count(rejected_serialize) > 0
	every case in rejected_serialize {
		not c3l.serialize(case.score)
	}
}

accepted_aggregate := [case | some case in data.aggregate; not case.error]

rejected_aggregate := [case | some case in data.aggregate; case.error]

test_aggregate_accepts if {
	count(accepted_aggregate) > 0
	every case in accepted_aggregate {
		c3l.aggregate(case.scores) == case.score
	}
}

test_aggregate_rejects if {
	count(rejected_aggregate) > 0
	every case in rejected_aggregate {
		not c3l.aggregate(case.scores)
	}
}

test_rounded if {
	count(data.rounded) > 0
	every case in data.rounded {
		c3l.half_stars(case.score) == case.half_stars
		c3l.quarter_stars(case.score) == case.quarter_stars
		c3l.ten_point(case.score) == case.ten_point
		c3l.hundred_point(case.score) == case.hundred_point
	}
}
