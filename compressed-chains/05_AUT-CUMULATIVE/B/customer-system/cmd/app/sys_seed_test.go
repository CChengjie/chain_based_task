package main

import "testing"

func TestSeedStaffUsesConfiguredPasswordHash(t *testing.T) {
	t.Setenv("SEED_STAFF_PASSWORD", "configured-seed-password")
	s := &state{dataPath: t.TempDir()}
	s.load()
	staff, ok := s.users["staff@example.test"]
	if !ok || staff.Password != "" || staff.PasswordHash == "" || !staff.Active {
		t.Fatalf("seed account must be active with a password hash: %+v", staff)
	}
	if !passwordMatches(staff, "configured-seed-password") || passwordMatches(staff, "correct-password") {
		t.Fatal("seed login did not use the configured password")
	}
}
