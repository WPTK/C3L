package c3l

import (
	"bytes"
	"encoding/json"
	"errors"
	"math/big"
	"os"
	"strconv"
	"testing"
)

type vectorFile map[string]json.RawMessage

func loadVectors(t *testing.T) vectorFile {
	t.Helper()
	raw, err := os.ReadFile("../../vectors/c3l-vectors.json")
	if err != nil {
		t.Fatal(err)
	}
	var f vectorFile
	if err := json.Unmarshal(raw, &f); err != nil {
		t.Fatal(err)
	}
	return f
}

// section decodes one list of cases. Fields are kept raw so that numbers are not forced to float64.
func section(t *testing.T, f vectorFile, name string) []map[string]json.RawMessage {
	t.Helper()
	var cases []map[string]json.RawMessage
	if err := json.Unmarshal(f[name], &cases); err != nil {
		t.Fatal(name, err)
	}
	return cases
}

func str(t *testing.T, c map[string]json.RawMessage, key string) string {
	t.Helper()
	var s string
	if err := json.Unmarshal(c[key], &s); err != nil {
		t.Fatalf("%s: %v", key, err)
	}
	return s
}

func isError(c map[string]json.RawMessage) bool { return string(c["error"]) == "true" }

// asInt reads a JSON value as a Go int. ok is false for anything that is not a JSON integer:
// Go's types already make such an input impossible to pass, so it counts as rejected.
func asInt(raw json.RawMessage) (n int, ok bool) {
	if len(raw) == 0 || !(raw[0] == '-' || (raw[0] >= '0' && raw[0] <= '9')) {
		return 0, false // a string, boolean, null, array or object
	}
	var num json.Number
	dec := json.NewDecoder(bytes.NewReader(raw))
	dec.UseNumber()
	if err := dec.Decode(&num); err != nil {
		return 0, false
	}
	v, err := strconv.Atoi(num.String())
	if err != nil {
		return 0, false
	}
	return v, true
}

func isC3LError(err error) bool { return err != nil && errors.Is(err, ErrC3L) }

func TestVectors(t *testing.T) {
	f := loadVectors(t)
	replayed := 0

	for _, c := range section(t, f, "validate") {
		replayed++
		want := string(c["valid"]) == "true"
		n, isInt := asInt(c["input"])
		got := isInt && IsValid(n)
		if got != want {
			t.Errorf("validate %s: got %v", c["input"], got)
		}
		if isInt {
			_, err := Validate(n)
			if (err == nil) != want {
				t.Errorf("Validate %s: err %v", c["input"], err)
			}
		}
	}

	for _, c := range section(t, f, "band") {
		replayed++
		n, _ := asInt(c["score"])
		got, err := Band(n)
		if err != nil || got != str(t, c, "band") {
			t.Errorf("band %d: %q %v", n, got, err)
		}
	}

	for _, c := range section(t, f, "parse") {
		replayed++
		in := str(t, c, "input")
		got, err := Parse(in)
		if isError(c) {
			if !isC3LError(err) {
				t.Errorf("parse %q: want error, got %d %v", in, got, err)
			}
			continue
		}
		want, _ := asInt(c["score"])
		if err != nil || got != want {
			t.Errorf("parse %q: got %d %v", in, got, err)
		}
	}

	for _, c := range section(t, f, "serialize") {
		replayed++
		n, isInt := asInt(c["score"])
		if isError(c) {
			if isInt {
				if _, err := Serialize(n); !isC3LError(err) {
					t.Errorf("serialize %s: want error, got %v", c["score"], err)
				}
			}
			continue
		}
		got, err := Serialize(n)
		if err != nil || got != str(t, c, "text") {
			t.Errorf("serialize %d: %q %v", n, got, err)
		}
	}

	for _, c := range section(t, f, "aggregate") {
		replayed++
		var raws []json.RawMessage
		if err := json.Unmarshal(c["scores"], &raws); err != nil {
			t.Fatal(err)
		}
		scores := make([]int, 0, len(raws))
		allInts := true
		for _, r := range raws {
			n, ok := asInt(r)
			allInts = allInts && ok
			scores = append(scores, n)
		}
		if isError(c) {
			if !allInts {
				continue // not representable as []int
			}
			if _, err := Aggregate(scores); !isC3LError(err) {
				t.Errorf("aggregate %s: want error, got %v", c["scores"], err)
			}
			continue
		}
		want, _ := asInt(c["score"])
		got, err := Aggregate(scores)
		if err != nil || got != want {
			t.Errorf("aggregate %s: got %d %v", c["scores"], got, err)
		}
	}

	for _, c := range section(t, f, "to_scale") {
		replayed++
		n, _ := asInt(c["score"])
		max := str(t, c, "max")
		got, err := ToScale(n, max)
		if isError(c) {
			if !isC3LError(err) {
				t.Errorf("to_scale %d %s: want error, got %v %v", n, max, got, err)
			}
			continue
		}
		if err != nil {
			t.Errorf("to_scale %d %s: %v", n, max, err)
			continue
		}
		if exact := got.Num().String() + "/" + got.Denom().String(); exact != str(t, c, "exact") {
			t.Errorf("to_scale %d %s: exact %s", n, max, exact)
		}
		if fixed, _ := ToFixed(got, 2); fixed != str(t, c, "fixed2") {
			t.Errorf("to_scale %d %s: fixed2 %s", n, max, fixed)
		}
	}

	for _, c := range section(t, f, "from_scale") {
		replayed++
		value, max := str(t, c, "value"), str(t, c, "max")
		got, err := FromScale(value, max)
		if isError(c) {
			if !isC3LError(err) {
				t.Errorf("from_scale %s %s: want error, got %d %v", value, max, got, err)
			}
			continue
		}
		want, _ := asInt(c["score"])
		if err != nil || got != want {
			t.Errorf("from_scale %s %s: got %d %v", value, max, got, err)
		}
	}

	for _, c := range section(t, f, "rounded") {
		replayed++
		w, _ := asInt(c["score"])
		half, _ := HalfStars(w)
		quarter, _ := QuarterStars(w)
		tenp, _ := TenPoint(w)
		hundred, _ := HundredPoint(w)
		checks := []struct {
			name, got, want string
		}{
			{"half_stars", fixed(half, 1), str(t, c, "half_stars")},
			{"quarter_stars", fixed(quarter, 2), str(t, c, "quarter_stars")},
			{"ten_point", fixed(tenp, 1), str(t, c, "ten_point")},
			{"hundred_point", strconv.Itoa(hundred), str(t, c, "hundred_point")},
		}
		for _, k := range checks {
			if k.got != k.want {
				t.Errorf("rounded %d %s: got %s want %s", w, k.name, k.got, k.want)
			}
		}
	}

	total := 0
	for name, raw := range f {
		if name == "format" || name == "description" {
			continue
		}
		var list []json.RawMessage
		if err := json.Unmarshal(raw, &list); err != nil {
			t.Fatal(name, err)
		}
		total += len(list)
	}
	if replayed != total {
		t.Errorf("replayed %d of %d vectors", replayed, total)
	}
	t.Logf("replayed %d vectors", replayed)
}

func fixed(x *big.Rat, places int) string {
	s, _ := ToFixed(x, places)
	return s
}

func TestRoundingIsExactAndHalfUp(t *testing.T) {
	cases := []struct {
		in     string
		places int
		want   string
	}{
		{"2.5", 0, "3"},
		{"-2.5", 0, "-2"},
		{"0.125", 2, "0.13"},
		{"-0.125", 2, "-0.12"},
		{"0.49999999999999999999", 0, "0"},
		{"0.005", 2, "0.01"},
		{"1e-3", 3, "0.001"},
	}
	for _, c := range cases {
		x, err := ParseDecimal(c.in)
		if err != nil {
			t.Fatal(c.in, err)
		}
		if got, _ := ToFixed(x, c.places); got != c.want {
			t.Errorf("ToFixed(%s, %d) = %s, want %s", c.in, c.places, got, c.want)
		}
	}
	if _, err := ToFixed(big.NewRat(1, 1), -1); !isC3LError(err) {
		t.Error("negative places must fail")
	}
}

func TestParseDecimalRejects(t *testing.T) {
	for _, s := range []string{"", "abc", "1/2", "0x10", "1_0", " 1", "1 ", ".5", "5.", "NaN", "Inf", "1e5000", "--1"} {
		if _, err := ParseDecimal(s); !isC3LError(err) {
			t.Errorf("ParseDecimal(%q) should fail, got %v", s, err)
		}
	}
}

func TestBandRangeAndEmptyAggregate(t *testing.T) {
	if lo, hi, err := BandRange("Good"); err != nil || lo != 211 || hi != 280 {
		t.Errorf("BandRange(Good) = %d %d %v", lo, hi, err)
	}
	if _, _, err := BandRange("Great"); !isC3LError(err) {
		t.Error("unknown band must fail")
	}
	if _, err := Aggregate(nil); !isC3LError(err) {
		t.Error("empty aggregate must fail")
	}
}
