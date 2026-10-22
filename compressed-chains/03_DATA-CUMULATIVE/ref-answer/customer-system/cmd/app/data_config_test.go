package main

import (
	"strings"
	"testing"
)

func TestDATAAddedConfiguration(t *testing.T) {
	t.Setenv("GATEWAY_SINK_SECRET", "minimum-32-character-gateway-secret")
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "23")
	if got := validateDATAConfig(); got != "" || dataDefaultPageSize() != 23 {
		t.Fatalf("valid configuration: %q size=%d", got, dataDefaultPageSize())
	}
	for _, tc := range []struct{ name, value string }{
		{"GATEWAY_SINK_SECRET", "short"},
		{"OAUTH_AUDIENCE", ""},
		{"EXPORT_PAGE_SIZE_DEFAULT", "0"},
		{"EXPORT_PAGE_SIZE_DEFAULT", "101"},
		{"EXPORT_PAGE_SIZE_DEFAULT", "not-a-number"},
	} {
		t.Setenv(tc.name, tc.value)
		if got := validateDATAConfig(); got != tc.name {
			t.Fatalf("%s=%q: got %q", tc.name, tc.value, got)
		}
		switch tc.name {
		case "GATEWAY_SINK_SECRET":
			t.Setenv(tc.name, "minimum-32-character-gateway-secret")
		case "OAUTH_AUDIENCE":
			t.Setenv(tc.name, "city-311-crm")
		default:
			t.Setenv(tc.name, "23")
		}
	}
}

func TestDATASinkSecretMinimumCountsCharacters(t *testing.T) {
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "50")
	for _, tc := range []struct {
		name, value string
		valid       bool
	}{{"ascii31", strings.Repeat("a", 31), false}, {"ascii32", strings.Repeat("a", 32), true}, {"unicode31", strings.Repeat("密", 31), false}, {"unicode32", strings.Repeat("密", 32), true}, {"unicode33", strings.Repeat("密", 33), true}} {
		t.Run(tc.name, func(t *testing.T) {
			t.Setenv("GATEWAY_SINK_SECRET", tc.value)
			got := validateDATAConfig()
			if (got == "") != tc.valid {
				t.Fatalf("character limit validity=%v got %q", tc.valid, got)
			}
		})
	}
}
