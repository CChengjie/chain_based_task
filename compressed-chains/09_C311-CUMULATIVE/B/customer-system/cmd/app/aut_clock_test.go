package main

import (
	"testing"
	"time"
)

func TestAUTClockRejectsPersistedServerInstantRollback(t *testing.T) {
	t.Setenv("BENCHMARK_NOW", "2030-01-01T00:00:00Z")
	s := autRuntimeTestState(t)
	autRecordClockLocked(s)
	s.saveLocked()
	restored := &state{dataPath: s.dataPath}
	restored.load()
	t.Setenv("BENCHMARK_NOW", "2029-12-31T23:59:59Z")
	if got := autStartupClockErrorLocked(restored); got != "BENCHMARK_NOW" {
		t.Fatalf("rollback accepted: %q", got)
	}
	t.Setenv("BENCHMARK_NOW", "2030-01-02T00:00:00Z")
	if got := autStartupClockErrorLocked(restored); got != "" {
		t.Fatalf("forward startup rejected: %q", got)
	}
}

func TestAUTClockChecksLegacyGeneratedMetadataNotBusinessDates(t *testing.T) {
	t.Setenv("BENCHMARK_NOW", "2020-01-01T00:00:00Z")
	s := autRuntimeTestState(t)
	s.workflows["future-business-date"] = autWorkflow{Trigger: autTrigger{Schedule: map[string]any{"at": "2099-01-01T00:00:00Z"}}}
	s.values["caller_business_instant"] = "2099-01-01T00:00:00Z"
	if got := autStartupClockErrorLocked(s); got != "" {
		t.Fatalf("caller date rejected startup: %q", got)
	}
	item := s.workflows["future-business-date"]
	item.UpdatedAt = "2020-01-01T00:00:01Z"
	s.workflows["future-business-date"] = item
	if got := autStartupClockErrorLocked(s); got != "BENCHMARK_NOW" {
		t.Fatal("legacy generated timestamp ignored")
	}
	t.Setenv("BENCHMARK_NOW", "")
	if got := autStartupClockErrorLocked(s); got != "" {
		t.Fatal("empty input should be absent")
	}
}

func TestAUTClockHighWaterNeverMovesBackwards(t *testing.T) {
	t.Setenv("BENCHMARK_NOW", "2020-01-01T00:00:00Z")
	s := autRuntimeTestState(t)
	s.values[autClockHighWaterKey] = "2030-01-01T00:00:00Z"
	autRecordClockLocked(s)
	if s.values[autClockHighWaterKey] != "2030-01-01T00:00:00Z" {
		t.Fatal("high water moved backwards")
	}
	// Offset-equivalent and exactly equal instants are legal.
	t.Setenv("BENCHMARK_NOW", "2030-01-01T01:00:00+01:00")
	if got := autStartupClockErrorLocked(s); got != "" {
		t.Fatal("equal instant rejected")
	}
	if _, err := time.Parse(time.RFC3339Nano, s.values[autClockHighWaterKey]); err != nil {
		t.Fatal(err)
	}
}

func TestAUTClockPreflightWorksWithoutDatabaseAndBeforeRestore(t *testing.T) {
	t.Setenv("BENCHMARK_NOW", "2030-01-01T00:00:00Z")
	s := autRuntimeTestState(t)
	if err := autRecordClockLocked(s); err != nil {
		t.Fatal(err)
	}
	// Simulate a fresh process that has not loaded its PostgreSQL state.
	fresh := &state{dataPath: s.dataPath}
	t.Setenv("BENCHMARK_NOW", "2029-01-01T00:00:00Z")
	if got := autStartupClockPreflight(fresh); got != "BENCHMARK_NOW" {
		t.Fatalf("offline preflight accepted rollback: %q", got)
	}
	t.Setenv("BENCHMARK_NOW", "2031-01-01T00:00:00Z")
	if got := autStartupClockPreflight(fresh); got != "" {
		t.Fatalf("forward preflight failed: %q", got)
	}
}
