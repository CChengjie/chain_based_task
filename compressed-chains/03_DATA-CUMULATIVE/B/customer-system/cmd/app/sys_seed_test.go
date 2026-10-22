package main

import "testing"

func TestSeedDirectoryPreservesAllAccounts(t *testing.T) {
	t.Setenv("SEED_STAFF_PASSWORD", "Configured-Seed-Password1!")
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	if err := seedDirectoryLocked(s); err != nil {
		t.Fatal(err)
	}
	if len(s.audit) != 8 {
		t.Fatalf("each new seeded account requires audit, got %d", len(s.audit))
	}
	if len(s.users) != 8 {
		t.Fatalf("seed accounts=%d", len(s.users))
	}
	for _, u := range s.users {
		if u.ID == "" || u.Password != "" || !u.Active || !passwordMatches(u, "Configured-Seed-Password1!") {
			t.Fatalf("invalid account %s", u.Email)
		}
	}
	original := s.users["platform.admin@city.example"]
	changed := original
	changed.PasswordHash, _ = hashPassword("Changed-Password1!")
	s.users[changed.Email] = changed
	if err := seedDirectoryLocked(s); err != nil {
		t.Fatal(err)
	}
	if len(s.audit) != 8 {
		t.Fatal("reseed duplicated account creation audit")
	}
	got := s.users[changed.Email]
	if got.ID != original.ID || got.PasswordHash != changed.PasswordHash {
		t.Fatal("reseed changed identity or password")
	}
}
