package main

import (
	"database/sql"
	"os"
	"path/filepath"
	"testing"
)

func TestSYSStateMigratesToPostgreSQLAndSurvivesRestart(t *testing.T) {
	dsn := os.Getenv("SYS_TEST_DATABASE_URL")
	if dsn == "" {
		t.Skip("set SYS_TEST_DATABASE_URL to an isolated PostgreSQL database")
	}
	db, err := sql.Open("pgx", dsn)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	dataPath := t.TempDir()
	legacy := sysTestState(t)
	legacy.dataPath = dataPath
	legacy.values["legacy"] = "before-migration"
	legacy.saveLocked()
	legacyBytes, err := os.ReadFile(filepath.Join(dataPath, "state.json"))
	if err != nil {
		t.Fatal(err)
	}
	first := &state{db: db, dataPath: dataPath, stop: make(chan struct{})}
	initializeDatabase(first)
	if !first.ready || first.values["legacy"] != "before-migration" {
		t.Fatalf("legacy state not imported: ready=%v values=%v err=%v", first.ready, first.values, first.dbErr)
	}
	first.mu.Lock()
	first.values["legacy"] = "after-migration"
	first.saveLocked()
	first.mu.Unlock()
	if current, err := os.ReadFile(filepath.Join(dataPath, "state.json")); err != nil || string(current) != string(legacyBytes) {
		t.Fatalf("PostgreSQL write changed legacy file: %v", err)
	}
	restarted := &state{db: db, dataPath: dataPath, stop: make(chan struct{})}
	initializeDatabase(restarted)
	if !restarted.ready || restarted.values["legacy"] != "after-migration" {
		t.Fatalf("restart did not load PostgreSQL state: ready=%v values=%v err=%v", restarted.ready, restarted.values, restarted.dbErr)
	}
	var migrationCount int
	if err := db.QueryRow(`SELECT count(*) FROM schema_migrations WHERE version = '002_sys_state'`).Scan(&migrationCount); err != nil || migrationCount != 1 {
		t.Fatalf("migration record: count=%d err=%v", migrationCount, err)
	}
}
