package app

import (
	"encoding/json"
	"errors"
	"testing"
)

// TestComposeConfigurationInputs covers CMP 3.1 to 3.3 for the two inputs this delivery adds.
func TestComposeConfigurationInputs(t *testing.T) {
	for _, testCase := range []struct{ input, value string }{
		{"ATTACHMENT_STORE_PATH", ""},
		{"ATTACHMENT_STORE_PATH", "relative/path"},
		{"ATTACHMENT_MAX_BYTES", ""},
		{"ATTACHMENT_MAX_BYTES", "0"},
		{"ATTACHMENT_MAX_BYTES", "26214401"},
		{"ATTACHMENT_MAX_BYTES", "lots"},
	} {
		setValidEnvironment(t)
		t.Setenv(testCase.input, testCase.value)
		_, err := LoadConfig()
		var configError *ConfigError
		if !errors.As(err, &configError) || configError.Input != testCase.input {
			t.Fatalf("%s=%q: expected a ConfigError naming it, got %v", testCase.input, testCase.value, err)
		}
	}
}

// TestRecordFilterForm covers IB 7.1-7.11 as CMP 10.13 and 10.14 read them.
func TestRecordFilterForm(t *testing.T) {
	fields := []ComposeField{
		{Handle: "name", Type: "TEXT", Active: true},
		{Handle: "population", Type: "INTEGER", Active: true},
		{Handle: "active", Type: "BOOLEAN", Active: true},
		{Handle: "map", Type: "FILE", Active: true, Multi: true},
		{Handle: "old", Type: "TEXT", Active: false},
	}
	good, failing := parseRecordFilters(fields, []string{`name:in:a\,b,c`, "population:ge:10", "active:eq:true", "map:present:true"})
	if failing != -1 || len(good) != 4 {
		t.Fatalf("expected four filters, got %v at %d", good, failing)
	}
	if values := good[0].Value.([]any); len(values) != 2 || values[0] != "a,b" {
		t.Fatalf("escape rule not applied: %v", values)
	}
	payload, _ := json.Marshal(good[1])
	if string(payload) != `{"field":"population","op":"ge","value":10}` {
		t.Fatalf("applied filter echo: %s", payload)
	}
	booleanPayload, _ := json.Marshal(good[2])
	if string(booleanPayload) != `{"field":"active","op":"eq","value":true}` {
		t.Fatalf("Boolean applied filter echo: %s", booleanPayload)
	}
	for position, bad := range [][]string{
		{"name:eq:x", "nope:eq:1"}, // undeclared field
		{"old:eq:x"},               // inactive field
		{"name:lt:x"},              // ordering operator on text
		{"map:eq:x"},               // FILE admits only present
		{"population:eq:ten"},      // value not a number
		{"active:eq:TRUE"},         // Boolean spelling is exact
		{"name:contains:x"},        // operator not in the annex
		{"name:eq:a\\x"},           // unknown escape
	} {
		want := len(bad) - 1
		if _, got := parseRecordFilters(fields, bad); got != want {
			t.Fatalf("case %d: expected failing_filter %d, got %d", position, want, got)
		}
	}
}
