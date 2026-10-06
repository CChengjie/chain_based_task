package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/mail"
	"sort"
	"strings"
	"time"
)

type dataImportOperation struct {
	OperationID string `json:"operation_id"`
	Kind        string `json:"kind"`
	Status      string `json:"status"`
	Progress    int    `json:"progress"`
	Result      any    `json:"result"`
	Error       any    `json:"error"`
	CreatedAt   string `json:"created_at"`
	UpdatedAt   string `json:"updated_at"`
	Actor       string `json:"actor"`
	Model       string `json:"model"`
	RecordCount int    `json:"record_count"`
}

type importedResident struct {
	Email, LoginIdentifier, DisplayName, ContactCategory, PreferredLanguage string
	EmailOptOut                                                             bool
}

type importIssue struct {
	Field string `json:"field"`
	Code  string `json:"code"`
}

func init() { registrations = append(registrations, registerDATAImports) }

func registerDATAImports(s *state, mux *http.ServeMux) {
	// DATA work-order 14.9-14.10 and 7.3: import operations are administrator-owned.
	admin := func(w http.ResponseWriter, r *http.Request) (string, bool) {
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return "", false
		}
		if !s.permitted(actor, "platform_administrator") && s.users[actor].ActorType != "platform_administrator" {
			apiError(w, http.StatusForbidden, "FORBIDDEN", "administrator required", false)
			return "", false
		}
		return actor, true
	}
	mux.HandleFunc("/api/v1/admin/imports", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost && r.Method != http.MethodGet {
			requireMethod(w, r, http.MethodGet)
			return
		}
		actor, ok := admin(w, r)
		if !ok {
			return
		}
		if r.Method == http.MethodGet {
			s.mu.Lock()
			items := make([]dataImportOperation, 0, len(s.imports))
			for _, operation := range s.imports {
				items = append(items, operation)
			}
			s.mu.Unlock()
			sort.Slice(items, func(i, j int) bool {
				if items[i].CreatedAt == items[j].CreatedAt {
					return items[i].OperationID < items[j].OperationID
				}
				return items[i].CreatedAt > items[j].CreatedAt
			})
			dataListResponse(w, r, dataListRows(items), dataListSpec{Fields: map[string]string{"model": "string", "status": "string", "created_at": "instant"}, Sortable: map[string]bool{"created_at": true, "status": true}, DefaultSort: "-created_at", ID: "operation_id"})
			return
		}
		if !strings.HasPrefix(r.Header.Get("Content-Type"), "application/json") {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{{Field: "/", Code: "INVALID_FORMAT"}}})
			return
		}
		body, err := io.ReadAll(io.LimitReader(r.Body, (8<<20)+1))
		if err != nil || len(body) > 8<<20 {
			jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{{Field: "/records", Code: "TOO_MANY_ITEMS"}}})
			return
		}
		rows, count, issue := decodeResidentImport(body)
		id := make([]byte, 16)
		if _, err := rand.Read(id); err != nil {
			http.Error(w, "operation unavailable", http.StatusInternalServerError)
			return
		}
		now := time.Now().UTC().Format(time.RFC3339Nano)
		op := dataImportOperation{OperationID: hex.EncodeToString(id), Kind: "resident_account_import", Status: "SUCCEEDED", Progress: 100, CreatedAt: now, UpdatedAt: now, Actor: actor, Model: "resident_account", RecordCount: count}
		s.mu.Lock()
		if issue == nil {
			issue = validateImportedResidents(s, rows)
		}
		if issue != nil {
			op.Status = "FAILED"
			op.Error = map[string]any{"error": "VALIDATION_ERROR", "errors": []importIssue{*issue}}
		} else {
			// Generate all identifiers before changing any account, so entropy
			// failure cannot leave a partially applied import.
			newIDs := map[string]string{}
			for _, row := range rows {
				if _, exists := s.users[row.Email]; exists {
					continue
				}
				accountID := make([]byte, 16)
				if _, err := rand.Read(accountID); err != nil {
					s.mu.Unlock()
					http.Error(w, "operation unavailable", http.StatusInternalServerError)
					return
				}
				newIDs[row.Email] = hex.EncodeToString(accountID)
			}
			for _, row := range rows {
				prior, exists := s.users[row.Email]
				if !exists {
					prior = user{ID: newIDs[row.Email], Email: row.Email, ActorType: "constituent", Active: true, CreatedAt: now}
				}
				prior.LoginIdentifier, prior.DisplayName, prior.ContactCategory = row.LoginIdentifier, row.DisplayName, row.ContactCategory
				prior.PreferredLanguage, prior.EmailOptOut = row.PreferredLanguage, row.EmailOptOut
				prior.UpdatedAt = now
				s.users[row.Email] = prior
				s.importedEmails[row.Email] = true
			}
			op.Result = map[string]any{"record_count": len(rows)}
		}
		s.imports[op.OperationID] = op
		s.recordLocked(actor, op.OperationID, "import."+strings.ToLower(op.Status), sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "operation", "after_values": sysAuditSnapshot(map[string]any{"model": "resident_account", "submitted_row_count": count, "status": op.Status})}))
		s.mu.Unlock()
		w.Header().Set("Location", "/api/v1/operations/"+op.OperationID)
		jsonResponse(w, http.StatusAccepted, op)
	})
	mux.HandleFunc("/api/v1/operations/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, http.StatusUnauthorized, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/operations/")
		op, exists := s.imports[id]
		if !exists || strings.Contains(id, "/") {
			apiError(w, http.StatusNotFound, "NOT_FOUND", "operation not found", false)
			return
		}
		if op.Actor != actor {
			apiError(w, http.StatusForbidden, "FORBIDDEN", "operation belongs to another actor", false)
			return
		}
		jsonResponse(w, http.StatusOK, op)
	})
}

func decodeResidentImport(body []byte) ([]importedResident, int, *importIssue) {
	var doc map[string]json.RawMessage
	if json.Unmarshal(body, &doc) != nil || doc == nil || len(doc) != 2 {
		return nil, 0, &importIssue{"/", "INVALID_FORMAT"}
	}
	if _, ok := doc["model"]; !ok {
		return nil, 0, &importIssue{"/model", "REQUIRED"}
	}
	if _, ok := doc["records"]; !ok {
		return nil, 0, &importIssue{"/records", "REQUIRED"}
	}
	var model string
	if json.Unmarshal(doc["model"], &model) != nil || model != "resident_account" {
		return nil, 0, &importIssue{"/model", "INVALID_VALUE"}
	}
	var rawRows []json.RawMessage
	if json.Unmarshal(doc["records"], &rawRows) != nil || rawRows == nil {
		return nil, 0, &importIssue{"/records", "INVALID_FORMAT"}
	}
	if len(rawRows) > 10000 {
		return nil, len(rawRows), &importIssue{"/records", "TOO_MANY_ITEMS"}
	}
	rows := make([]importedResident, 0, len(rawRows))
	for index, raw := range rawRows {
		var fields map[string]json.RawMessage
		if json.Unmarshal(raw, &fields) != nil || fields == nil {
			return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d", index), "INVALID_FORMAT"}
		}
		for key := range fields {
			switch key {
			case "email", "login_identifier", "display_name", "contact_category", "preferred_language", "email_opt_out":
			default:
				return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d/%s", index, key), "INVALID_VALUE"}
			}
		}
		field := func(key string, required bool) (string, *importIssue) {
			raw, present := fields[key]
			if !present {
				if required {
					return "", &importIssue{fmt.Sprintf("/records/%d/%s", index, key), "REQUIRED"}
				}
				return "", nil
			}
			var value string
			if json.Unmarshal(raw, &value) != nil || strings.TrimSpace(value) == "" {
				return "", &importIssue{fmt.Sprintf("/records/%d/%s", index, key), "INVALID_FORMAT"}
			}
			return value, nil
		}
		var row importedResident
		var issue *importIssue
		if row.Email, issue = field("email", true); issue != nil {
			return nil, len(rawRows), issue
		}
		row.Email = strings.ToLower(strings.TrimSpace(row.Email))
		parsed, err := mail.ParseAddress(row.Email)
		if err != nil || parsed.Address != row.Email || strings.ContainsAny(row.Email, " \t\r\n") {
			return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d/email", index), "INVALID_FORMAT"}
		}
		if row.LoginIdentifier, issue = field("login_identifier", true); issue != nil {
			return nil, len(rawRows), issue
		}
		if !localIdentifier.MatchString(row.LoginIdentifier) {
			return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d/login_identifier", index), "INVALID_FORMAT"}
		}
		row.LoginIdentifier = strings.ToLower(row.LoginIdentifier)
		if row.DisplayName, issue = field("display_name", true); issue != nil {
			return nil, len(rawRows), issue
		}
		if row.ContactCategory, issue = field("contact_category", true); issue != nil {
			return nil, len(rawRows), issue
		}
		row.PreferredLanguage = "EN"
		if _, present := fields["preferred_language"]; present {
			if row.PreferredLanguage, issue = field("preferred_language", false); issue != nil {
				return nil, len(rawRows), issue
			}
			if row.PreferredLanguage != "EN" && row.PreferredLanguage != "ES" && row.PreferredLanguage != "VI" {
				return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d/preferred_language", index), "INVALID_VALUE"}
			}
		}
		if raw, present := fields["email_opt_out"]; present && (string(raw) == "null" || json.Unmarshal(raw, &row.EmailOptOut) != nil) {
			return nil, len(rawRows), &importIssue{fmt.Sprintf("/records/%d/email_opt_out", index), "INVALID_FORMAT"}
		}
		rows = append(rows, row)
	}
	return rows, len(rawRows), nil
}

func validateImportedResidents(s *state, rows []importedResident) *importIssue {
	seenEmails := map[string]bool{}
	seenLogins := map[string]bool{}
	for index, row := range rows {
		if !cmpContactCategoryAssignableLocked(s, row.ContactCategory) {
			code := "INACTIVE_VALUE"
			if _, exists := s.categories[row.ContactCategory]; !exists {
				code = "INVALID_VALUE"
			}
			return &importIssue{fmt.Sprintf("/records/%d/contact_category", index), code}
		}
		if seenEmails[row.Email] {
			return &importIssue{fmt.Sprintf("/records/%d/email", index), "DUPLICATE"}
		}
		seenEmails[row.Email] = true
		if seenLogins[row.LoginIdentifier] {
			return &importIssue{fmt.Sprintf("/records/%d/login_identifier", index), "DUPLICATE"}
		}
		seenLogins[row.LoginIdentifier] = true
		for email, existing := range s.users {
			if strings.EqualFold(email, row.Email) && !s.importedEmails[strings.ToLower(email)] {
				return &importIssue{fmt.Sprintf("/records/%d/email", index), "DUPLICATE"}
			}
			if existing.LoginIdentifier == row.LoginIdentifier && !strings.EqualFold(email, row.Email) {
				return &importIssue{fmt.Sprintf("/records/%d/login_identifier", index), "DUPLICATE"}
			}
		}
	}
	return nil
}
