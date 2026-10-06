package main

import (
	"bytes"
	"database/sql"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestDATACLIRejectsBadImportBeforeConnecting(t *testing.T) {
	t.Setenv("DATABASE_URL", "postgres://unreachable.invalid/test")
	file := filepath.Join(t.TempDir(), "bad.json")
	os.WriteFile(file, []byte(`{"model":"resident_account","records":[{"email":"broken"}]}`), 0600)
	var out, diagnostic bytes.Buffer
	if runDATACLI([]string{"import", file}, &out, &diagnostic) == 0 || out.Len() != 0 || !strings.Contains(diagnostic.String(), "VALIDATION_ERROR") {
		t.Fatalf("bad import out=%s diagnostic=%s", out.String(), diagnostic.String())
	}
}
func TestDATACLIExportUsesSecretFreeAnnexProjection(t *testing.T) {
	s := &state{users: map[string]user{"resident@test": {ID: "r-1", Email: "resident@test", ActorType: "constituent", Password: "plain-secret", PasswordHash: "hash-secret", Active: true}}, roles: map[string]map[string]bool{}}
	var out, diagnostic bytes.Buffer
	if writeDATACLIExport(s, "accounts", &out, &diagnostic) != 0 {
		t.Fatal(diagnostic.String())
	}
	if strings.Contains(out.String(), "secret") || strings.Contains(out.String(), "Password") {
		t.Fatal("secret in CLI export")
	}
	var body map[string]any
	if json.Unmarshal(out.Bytes(), &body) != nil || len(body["items"].([]any)) != 1 {
		t.Fatal("invalid export envelope")
	}
}

func TestDATAExportRetainsCurrentDepartmentAndDistrictScope(t *testing.T) {
	s := &state{users: map[string]user{"staff@test": {ID: "s-1", Email: "staff@test", ActorType: "staff", DepartmentCodes: []string{"SANITATION", "STREETS"}, DistrictCodes: []string{"NORTH", "CENTRAL"}}}, roles: map[string]map[string]bool{}}
	rows := requiredExportRowsLocked(s, "accounts", time.Time{})
	departments := rows[0]["department_codes"].([]string)
	districts := rows[0]["district_codes"].([]string)
	if len(departments) != 2 || departments[0] != "SANITATION" || len(districts) != 2 || districts[0] != "CENTRAL" {
		t.Fatalf("membership projection %v", rows)
	}
}

func TestDATACLIRealPostgresImportExportAtomic(t *testing.T) {
	databaseURL := os.Getenv("DATA_CLI_TEST_DATABASE_URL")
	if databaseURL == "" {
		t.Skip("requires isolated PostgreSQL fixture")
	}
	t.Setenv("DATABASE_URL", databaseURL)
	db, err := sql.Open("pgx", databaseURL)
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	_, err = db.Exec(`CREATE TABLE IF NOT EXISTS sys_state(id integer primary key,payload jsonb not null)`)
	if err != nil {
		t.Fatal(err)
	}
	persisted := persistedState{Values: map[string]string{}, Roles: map[string]map[string]bool{}, Users: map[string]user{}, Sessions: map[string]string{"keep-session": "staff@test"}, ImportedEmails: map[string]bool{}, Categories: map[string]map[string]any{"RESIDENT": {"active": true}}}
	raw, _ := json.Marshal(persisted)
	if _, err = db.Exec(`INSERT INTO sys_state VALUES(1,$1) ON CONFLICT(id) DO UPDATE SET payload=EXCLUDED.payload`, string(raw)); err != nil {
		t.Fatal(err)
	}
	file := filepath.Join(t.TempDir(), "residents.json")
	os.WriteFile(file, []byte(`{"model":"resident_account","records":[{"email":"cli-resident@example.test","login_identifier":"cli_resident","display_name":"CLI Resident","contact_category":"RESIDENT"}]}`), 0600)
	var out, diagnostic bytes.Buffer
	if runDATACLI([]string{"import", file}, &out, &diagnostic) != 0 {
		t.Fatalf("import failed: %s", diagnostic.String())
	}
	if err = db.QueryRow(`SELECT payload FROM sys_state WHERE id=1`).Scan(&raw); err != nil {
		t.Fatal(err)
	}
	var committed persistedState
	if json.Unmarshal(raw, &committed) != nil {
		t.Fatal("invalid JSONB")
	}
	id := committed.Users["cli-resident@example.test"].ID
	if id == "" || committed.Sessions["keep-session"] != "staff@test" || len(committed.DomainEvents) == 0 {
		t.Fatalf("import lost state or log")
	}
	out.Reset()
	diagnostic.Reset()
	if runDATACLI([]string{"import", file}, &out, &diagnostic) != 0 {
		t.Fatal(diagnostic.String())
	}
	if err = db.QueryRow(`SELECT payload FROM sys_state WHERE id=1`).Scan(&raw); err != nil {
		t.Fatal(err)
	}
	json.Unmarshal(raw, &committed)
	if committed.Users["cli-resident@example.test"].ID != id || len(committed.Users) != 1 {
		t.Fatal("repeat import did not preserve identity")
	}
	out.Reset()
	diagnostic.Reset()
	if runDATACLI([]string{"export", "accounts"}, &out, &diagnostic) != 0 || !strings.Contains(out.String(), "cli-resident@example.test") {
		t.Fatalf("export %s diagnostic %s", out.String(), diagnostic.String())
	}
}
