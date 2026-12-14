// Command c3lcel evaluates the CEL expressions in expressions/ over testdata.json,
// which is generated from vectors/c3l-vectors.json, using the cel-go implementation.
// Maintained by WPTK, MIT license.
//
// Run from this directory: go run .
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"

	"cel.dev/cel-go/cel"
	"cel.dev/cel-go/ext"
)

// compile reads expressions/<name>.cel and compiles it with one dynamic variable, x.
func compile(env *cel.Env, name string) cel.Program {
	source, err := os.ReadFile(filepath.Join("expressions", name+".cel"))
	if err != nil {
		fail("%v", err)
	}
	ast, issues := env.Compile(strings.TrimSpace(string(source)))
	if issues != nil && issues.Err() != nil {
		fail("%s.cel: %v", name, issues.Err())
	}
	program, err := env.Program(ast)
	if err != nil {
		fail("%s.cel: %v", name, err)
	}
	return program
}

func fail(format string, args ...any) {
	fmt.Fprintf(os.Stderr, "FAIL "+format+"\n", args...)
	os.Exit(1)
}

// native turns decoded JSON into values CEL reads: whole numbers become int64,
// numbers with a fraction become float64.
func native(v any) any {
	switch t := v.(type) {
	case json.Number:
		if i, err := t.Int64(); err == nil && !strings.ContainsAny(t.String(), ".eE") {
			return i
		}
		f, _ := t.Float64()
		return f
	case []any:
		out := make([]any, len(t))
		for i, e := range t {
			out[i] = native(e)
		}
		return out
	case map[string]any:
		out := make(map[string]any, len(t))
		for k, e := range t {
			out[k] = native(e)
		}
		return out
	}
	return v
}

func main() {
	raw, err := os.ReadFile("testdata.json")
	if err != nil {
		fail("%v", err)
	}
	decoder := json.NewDecoder(bytes.NewReader(raw))
	decoder.UseNumber()
	var data map[string][]map[string]any
	var doc map[string]any
	if err := decoder.Decode(&doc); err != nil {
		fail("testdata.json: %v", err)
	}
	data = map[string][]map[string]any{}
	for _, section := range []string{"validate", "band", "parse", "serialize"} {
		list, _ := doc[section].([]any)
		for _, c := range list {
			data[section] = append(data[section], native(c).(map[string]any))
		}
		if len(data[section]) == 0 {
			fail("testdata.json has no %s cases", section)
		}
	}

	env, err := cel.NewEnv(cel.Variable("x", cel.DynType), ext.Strings())
	if err != nil {
		fail("%v", err)
	}
	valid := compile(env, "valid")
	band := compile(env, "band")
	serialized := compile(env, "serialized")
	parse := compile(env, "parse")
	serialize := compile(env, "serialize")

	eval := func(p cel.Program, x any) any {
		out, _, err := p.Eval(map[string]any{"x": x})
		if err != nil {
			fail("evaluating with x=%v: %v", x, err)
		}
		return out.Value()
	}

	checked := 0
	expect := func(section string, c map[string]any, got, want any) {
		if fmt.Sprint(got) != fmt.Sprint(want) {
			fail("%s %v: got %v, want %v", section, c, got, want)
		}
		checked++
	}

	for _, c := range data["validate"] {
		expect("validate", c, eval(valid, c["input"]), c["valid"])
	}
	for _, c := range data["band"] {
		expect("band", c, eval(band, c["score"]), c["band"])
	}
	for _, x := range []any{int64(0), int64(351), 267.5, "267", nil, true} {
		expect("band rejects", map[string]any{"x": x}, eval(band, x), "")
	}
	for _, c := range data["parse"] {
		input := c["input"]
		if _, bad := c["error"]; bad {
			expect("parse rejects", c, eval(serialized, input), false)
			expect("parse rejects", c, eval(parse, input), int64(0))
		} else {
			expect("parse accepts", c, eval(serialized, input), true)
			expect("parse accepts", c, eval(parse, input), c["score"])
		}
	}
	for _, c := range data["serialize"] {
		if _, bad := c["error"]; bad {
			expect("serialize rejects", c, eval(serialize, c["score"]), "")
		} else {
			expect("serialize accepts", c, eval(serialize, c["score"]), c["text"])
		}
	}
	fmt.Printf("ok: %d CEL checks passed\n", checked)
}
