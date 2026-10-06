package main

import (
	"context"
	"crypto/rand"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"time"
)

// CLI maintenance reads the same committed row as the HTTP application. Imports
// lock that row and apply the HTTP import validator atomically; no listener starts.
func runDATACLI(args []string, out, diagnostic io.Writer) int {
	fail := func(code, message string) int {
		_ = json.NewEncoder(diagnostic).Encode(map[string]string{"error": code, "message": message})
		return 1
	}
	if len(args) != 2 {
		return fail("VALIDATION_ERROR", "usage: export <accounts|audit-events> or import <file>")
	}
	if args[0] == "export" && args[1] != "accounts" && args[1] != "audit-events" {
		return fail("VALIDATION_ERROR", "unknown export entity")
	}
	var rows []importedResident
	if args[0] == "import" {
		file, err := os.Open(args[1])
		if err != nil {
			return fail("OPERATION_FAILED", "cannot read import file")
		}
		defer file.Close()
		body, err := io.ReadAll(io.LimitReader(file, (8<<20)+1))
		if err != nil || len(body) > 8<<20 {
			return fail("VALIDATION_ERROR", "import exceeds size limit")
		}
		var issue *importIssue
		rows, _, issue = decodeResidentImport(body)
		if issue != nil {
			_ = json.NewEncoder(diagnostic).Encode(map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{*issue}})
			return 1
		}
	}
	databaseURL := os.Getenv("DATABASE_URL")
	if databaseURL == "" {
		return fail("OPERATION_FAILED", "DATABASE_URL is required")
	}
	db, err := sql.Open("pgx", databaseURL)
	if err != nil {
		return fail("OPERATION_FAILED", "database unavailable")
	}
	defer db.Close()
	ctx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
	defer cancel()
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return fail("OPERATION_FAILED", "database unavailable")
	}
	defer tx.Rollback()
	var raw []byte
	if err = tx.QueryRowContext(ctx, `SELECT payload FROM sys_state WHERE id=1 FOR UPDATE`).Scan(&raw); err != nil {
		return fail("OPERATION_FAILED", "committed application state unavailable")
	}
	var persisted persistedState
	if json.Unmarshal(raw, &persisted) != nil {
		return fail("OPERATION_FAILED", "committed state is invalid")
	}
	s := &state{}
	s.restore(persisted)
	if args[0] == "export" {
		return writeDATACLIExport(s, args[1], out, diagnostic)
	}
	if issue := validateImportedResidents(s, rows); issue != nil {
		_ = json.NewEncoder(diagnostic).Encode(map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{*issue}})
		return 1
	}
	if s.users == nil {
		s.users = map[string]user{}
	}
	if s.importedEmails == nil {
		s.importedEmails = map[string]bool{}
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	for _, row := range rows {
		prior, exists := s.users[row.Email]
		if !exists {
			b := make([]byte, 16)
			if _, err := rand.Read(b); err != nil {
				return fail("TEMPORARILY_UNAVAILABLE", "identifier unavailable")
			}
			prior = user{ID: hex.EncodeToString(b), Email: row.Email, ActorType: "constituent", Active: true, CreatedAt: now}
		}
		prior.LoginIdentifier, prior.DisplayName, prior.ContactCategory = row.LoginIdentifier, row.DisplayName, row.ContactCategory
		prior.PreferredLanguage, prior.EmailOptOut, prior.UpdatedAt = row.PreferredLanguage, row.EmailOptOut, now
		s.users[row.Email] = prior
		s.importedEmails[row.Email] = true
	}
	// Maintain the same persistent domain log and before/after fingerprint as HTTP.
	fp, events := s.pendingDATAEventsLocked()
	s.domainEvents = append(s.domainEvents, events...)
	s.domainFingerprints = fp
	s.audit = append(s.audit, auditEvent{Actor: "", Object: "resident_account", Action: "import.succeeded", Time: now, Metadata: map[string]string{"source_channel": "cli", "row_count": fmt.Sprint(len(rows)), "outcome": "SUCCEEDED"}})
	raw, err = json.Marshal(s.persisted())
	if err != nil {
		return fail("OPERATION_FAILED", "state encoding failed")
	}
	if _, err = tx.ExecContext(ctx, `UPDATE sys_state SET payload=$1 WHERE id=1`, string(raw)); err != nil {
		return fail("OPERATION_FAILED", "import commit failed")
	}
	if err = tx.Commit(); err != nil {
		return fail("OPERATION_FAILED", "import commit failed")
	}
	if err := json.NewEncoder(out).Encode(map[string]any{"status": "SUCCEEDED", "record_count": len(rows)}); err != nil {
		return fail("OPERATION_FAILED", "import committed but output unavailable")
	}
	return 0
}

func writeDATACLIExport(s *state, entity string, out, diagnostic io.Writer) int {
	rows := requiredExportRowsLocked(s, entity, time.Time{})
	if err := json.NewEncoder(out).Encode(map[string]any{"items": rows, "next_page_token": nil, "generated_at": time.Now().UTC().Format(time.RFC3339)}); err != nil {
		_ = json.NewEncoder(diagnostic).Encode(map[string]string{"error": "OPERATION_FAILED", "message": "export output unavailable"})
		return 1
	}
	return 0
}
