package main

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"mime"
	"net/http"
	"strconv"
	"strings"
	"time"
)

func dataOperationProjection(operation dataImportOperation) map[string]any {
	row := dataObject(operation)
	delete(row, "document")
	delete(row, "actor")
	delete(row, "correlation_id")
	return row
}
func submitDATAImportLocked(s *state, actor string, body []byte) (dataImportOperation, error) {
	s.ensureDATAStateLocked()
	id, e := newSessionToken()
	if e != nil {
		return dataImportOperation{}, e
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	operation := dataImportOperation{OperationID: id, Kind: "resident_account_import", Status: "PENDING", Progress: 0, CreatedAt: now, UpdatedAt: now, Actor: actor, CorrelationID: s.requestID, Model: "resident_account", Document: append(json.RawMessage{}, body...)}
	// Preserve malformed JSON as quoted bytes so even a failing import is a
	// durable asynchronous operation instead of breaking state serialization.
	if !json.Valid(body) {
		operation.Document, _ = json.Marshal(string(body))
	}
	var doc struct {
		Records []json.RawMessage `json:"records"`
	}
	_ = json.Unmarshal(body, &doc)
	operation.RecordCount = len(doc.Records)
	s.data.Imports[id] = operation
	s.saveLocked()
	return operation, s.transactionError
}
func processDATAImports(s *state) {
	if !s.hasPendingDATAWork("operation", "status", []string{"PENDING", "RUNNING"}) {
		return
	}
	s.txMu.Lock()
	defer s.txMu.Unlock()
	s.mu.Lock()
	defer s.mu.Unlock()
	base := s.ctx
	if base == nil {
		base = context.Background()
	}
	commitContext, cancel := context.WithTimeout(base, 2*time.Minute)
	defer cancel()
	if err := s.beginDATAChangeLocked(commitContext); err != nil {
		s.dbErr = err
		return
	}
	defer s.cancelDATAChangeLocked()
	s.ensureDATAStateLocked()
	for id, op := range s.data.Imports {
		if op.Status != "PENDING" && op.Status != "RUNNING" {
			continue
		}
		previous, _ := json.Marshal(s.snapshot())
		s.transactionError = nil
		s.requestActive = true
		s.requestActor = op.Actor
		s.requestID = op.CorrelationID
		rows, _, issue := decodeResidentImportState(s, op.Document)
		count := op.RecordCount
		if issue == nil {
			issue = validateImportedResidents(s, rows)
		}
		now := time.Now().UTC().Format(time.RFC3339Nano)
		if issue == nil {
			for _, row := range rows {
				u, exists := s.users[row.Email]
				if !exists {
					accountID, e := newSessionToken()
					if e != nil {
						s.transactionError = e
						break
					}
					u = user{ID: accountID, Email: row.Email, ActorType: "constituent", Active: true, CreatedAt: now, Roles: []string{"constituent"}}
				}
				u.LoginIdentifier, u.DisplayName, u.ContactCategory = row.LoginIdentifier, row.DisplayName, row.ContactCategory
				u.PreferredLanguage, u.EmailOptOut = row.PreferredLanguage, row.EmailOptOut
				s.users[row.Email] = u
				s.data.ImportedEmails[row.Email] = true
			}
			op.Status = "SUCCEEDED"
			op.Result = map[string]any{"record_count": len(rows)}
			op.Error = nil
		} else {
			op.Status = "FAILED"
			op.Result = nil
			op.Error = map[string]any{"error": "VALIDATION_ERROR", "message": "import validation failed", "retryable": false, "errors": []importIssue{*issue}}
		}
		op.Progress = 100
		op.UpdatedAt = now
		op.Document = nil
		s.data.Imports[id] = op
		s.recordLocked(op.Actor, "resident_account", "import."+strings.ToLower(op.Status), map[string]string{"model": "resident_account", "row_count": strconv.Itoa(count), "outcome": op.Status, "instant": now})
		s.requestActive = false
		if s.transactionError == nil {
			s.transactionError = s.finishDATAChangeLocked(commitContext)
		}

		if s.transactionError != nil {
			var restored persistedState
			_ = json.Unmarshal(previous, &restored)
			s.restore(restored)
		}
		s.requestActor = ""
		s.requestID = ""
		return
	}
}
func startDATAWorker(s *state) {
	go func() {
		ticker := time.NewTicker(100 * time.Millisecond)
		defer ticker.Stop()
		for {
			select {
			case <-ticker.C:
				processDATAImports(s)
			case <-s.stop:
				return
			case <-s.ctx.Done():
				return
			}
		}
	}()
}
func waitDATAImport(ctx context.Context, s *state, id string) (dataImportOperation, error) {
	for {
		processDATAImports(s)
		s.mu.Lock()
		operation, ok := s.data.Imports[id]
		s.mu.Unlock()
		if !ok {
			return operation, errors.New("operation missing")
		}
		if operation.Status == "SUCCEEDED" {
			return operation, nil
		}
		if operation.Status == "FAILED" || operation.Status == "CANCELLED" {
			return operation, errors.New("operation failed")
		}
		select {
		case <-ctx.Done():
			return operation, ctx.Err()
		case <-time.After(50 * time.Millisecond):
		}
	}
}
func registerDATAImports(s *state, mux routeRegistrar) {
	mux.HandleFunc("/api/v1/admin/imports", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "GET" && r.Method != "POST" {
			requireMethod(w, r, "GET")
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := dataAdminLocked(w, r, s)
		if !ok {
			return
		}
		s.ensureDATAStateLocked()
		if r.Method == "GET" {
			rows := []map[string]any{}
			for _, operation := range s.data.Imports {
				rows = append(rows, dataOperationProjection(operation))
			}
			serveDATAListLocked(w, r, s, "imports", actor, rows)
			return
		}
		media, _, e := mime.ParseMediaType(r.Header.Get("Content-Type"))
		if e != nil || media != "application/json" {
			dataIssue(w, "/", "INVALID_FORMAT")
			return
		}
		body, e := io.ReadAll(io.LimitReader(r.Body, 64<<20))
		if e != nil {
			dataIssue(w, "/", "INVALID_FORMAT")
			return
		}
		operation, e := submitDATAImportLocked(s, actor, body)
		if e != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "cannot accept import", true)
			return
		}
		w.Header().Set("Location", "/api/v1/operations/"+operation.OperationID)
		jsonResponse(w, 202, dataOperationProjection(operation))
	})
	mux.HandleFunc("/api/v1/operations/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/operations/")
		op, ok := s.data.Imports[id]
		if !ok {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		if op.Actor != actor {
			apiError(w, 403, "FORBIDDEN", "operation belongs to another actor", false)
			return
		}
		jsonResponse(w, 200, dataOperationProjection(op))
	})
}
func init() { registrations = append(registrations, registerDATAImports) }
