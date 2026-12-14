// Replays testdata.json, which is generated from vectors/c3l-vectors.json.
// Run: cue vet -c c3l.cue c3l_check.cue testdata.json
// Every case unifies with the result computed by c3l.cue, so a wrong result is
// a conflict and cue vet fails.
package c3l

format:      1
description: string

validate: [...{
	input: _
	valid: bool
	run:  #IsValid & {x: input}
	valid: run.ok
}]

band: [...{
	score: #Score
	band:  #Band
	run:  #BandOf & {"score": score}
	band:  run.out
}]

// A parse case either has the score the text parses to, or "error": true.
parse: [...{
	input: string
	{
		score: #Score
		run:  #Parse & {text: input}
		run: ok: true
		score: run.out
	} | {
		error: true
		run:  #Parse & {text: input}
		run: ok: false
	}
}]

serialize: [...{
	score: _
	{
		text: string
		run: #Serialize & {"score": score}
		text: run.out
	} | {
		error: true
		run:  #IsValid & {x: score}
		run: ok: false
	}
}]

aggregate: [...{
	scores: _
	{
		score: #Score
		run:  #Aggregate & {"scores": scores}
		run: ok: true
		score: run.out
	} | {
		error: true
		run:  #Aggregate & {"scores": scores}
		run: ok: false
	}
}]

rounded: [...{
	score: #Score
	run:  #Rounded & {"score": score}
	half_stars:    run.half_stars
	quarter_stars: run.quarter_stars
	ten_point:     run.ten_point
	hundred_point: run.hundred_point
}]
