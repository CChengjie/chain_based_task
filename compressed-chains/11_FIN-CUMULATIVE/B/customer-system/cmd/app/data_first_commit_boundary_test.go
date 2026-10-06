package main

import (
	"testing"
)

func TestDATAFirstCommitPreservesCreationInstantUntilActualUpdate(t *testing.T) {
	s := &state{dataPath: t.TempDir(), users: map[string]user{"seed": {ID: "seed-id", Email: "seed", Active: true, ActorType: "constituent", CreatedAt: "2020-01-01T00:00:00Z", UpdatedAt: "2020-01-01T00:00:00Z"}}, roles: map[string]map[string]bool{}, values: map[string]string{}}
	s.commitDATAStateLocked()
	if s.users["seed"].UpdatedAt != s.users["seed"].CreatedAt {
		t.Fatal("initial baseline falsely touched account")
	}
	prior := s.users["seed"].UpdatedAt
	account := s.users["seed"]
	account.DisplayName = "Actual update"
	s.users["seed"] = account
	s.commitDATAStateLocked()
	if s.users["seed"].UpdatedAt == prior || s.users["seed"].CreatedAt != "2020-01-01T00:00:00Z" {
		t.Fatal("actual update did not advance updated_at")
	}
}
func TestDATAImportDistinguishesUnknownAndInactiveCategory(t *testing.T) {
	s := &state{users: map[string]user{}, importedEmails: map[string]bool{}, categories: map[string]map[string]any{"INACTIVE": {"active": false}}}
	row := importedResident{Email: "resident@example.test", LoginIdentifier: "resident", ContactCategory: "UNKNOWN"}
	if issue := validateImportedResidents(s, []importedResident{row}); issue == nil || issue.Code != "INVALID_VALUE" {
		t.Fatal("unknown category was not INVALID_VALUE")
	}
	row.ContactCategory = "INACTIVE"
	if issue := validateImportedResidents(s, []importedResident{row}); issue == nil || issue.Code != "INACTIVE_VALUE" {
		t.Fatal("inactive category was not INACTIVE_VALUE")
	}
}
