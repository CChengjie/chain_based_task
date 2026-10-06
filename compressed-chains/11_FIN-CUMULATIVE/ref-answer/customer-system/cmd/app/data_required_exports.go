package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"fmt"
	"net/http"
	"os"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

type requiredExportSnapshot struct {
	client, entity, since      string
	queryBinding, scopeBinding string
	pageSize                   int
	items                      []map[string]any
	created                    time.Time
}

func init() { registrations = append(registrations, registerDATARequiredExports) }

func registerDATARequiredExports(s *state, mux *http.ServeMux) {
	verifier := newIntegrationBearerVerifier(os.Getenv("OIDC_ISSUER_URL"), os.Getenv("OAUTH_AUDIENCE"), nil)
	var snapshotsMu sync.Mutex
	snapshots := map[string]requiredExportSnapshot{}
	var ratesMu sync.Mutex
	rates := map[string][]time.Time{}
	mux.HandleFunc("/api/v1/export/", func(w http.ResponseWriter, r *http.Request) {
		// Preserve DATA entities; City311 adds accepted-domain projections.
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		entity := strings.TrimPrefix(r.URL.Path, "/api/v1/export/")
		if entity != "accounts" && entity != "audit-events" && entity != "constituents" && entity != "service-requests" {
			jsonResponse(w, http.StatusNotFound, map[string]any{"error": "NOT_FOUND", "retryable": false})
			return
		}
		clientID, code := verifier.verify(r, "crm.export", s.lookupIntegrationClient)
		if code != "" {
			status := http.StatusUnauthorized
			if code == "INSUFFICIENT_SCOPE" {
				status = http.StatusForbidden
			}
			jsonResponse(w, status, map[string]any{"error": code, "retryable": false})
			return
		}
		filters, queryBinding, filtersOK := rptIntegrationFilters(w, r, entity)
		if !filtersOK {
			return
		}
		s.mu.Lock()
		scopeActor, scopeBinding, scopeOK := rptIntegrationScopeLocked(s, clientID)
		s.mu.Unlock()
		if !scopeOK {
			apiError(w, 403, "FORBIDDEN", "integration record authority revoked", false)
			return
		}
		pageSize := dataDefaultPageSize()
		if raw := r.URL.Query().Get("page_size"); raw != "" {
			parsed, err := strconv.Atoi(raw)
			if err != nil || parsed < 1 || parsed > 100 {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER", "retryable": false})
				return
			}
			pageSize = parsed
		}
		since := r.URL.Query().Get("updated_since")
		var sinceAt time.Time
		if since != "" {
			var err error
			sinceAt, err = time.Parse(time.RFC3339, since)
			if err != nil {
				jsonResponse(w, http.StatusUnprocessableEntity, map[string]any{"error": "INVALID_FILTER", "retryable": false})
				return
			}
		}
		now := time.Now().UTC()
		// DATA work-order 13.11: a separate rolling minute applies to each client.
		ratesMu.Lock()
		recent := rates[clientID][:0]
		for _, instant := range rates[clientID] {
			if now.Sub(instant) < time.Minute {
				recent = append(recent, instant)
			}
		}
		if len(recent) >= 60 {
			rates[clientID] = recent
			ratesMu.Unlock()
			// DATA work-order 9.8: report when the oldest request leaves the rolling window.
			remaining := time.Minute - now.Sub(recent[0])
			retryAfter := int((remaining + time.Second - 1) / time.Second)
			if retryAfter < 1 {
				retryAfter = 1
			}
			w.Header().Set("Retry-After", strconv.Itoa(retryAfter))
			jsonResponse(w, http.StatusTooManyRequests, map[string]any{"error": "RATE_LIMITED", "retryable": true})
			return
		}
		rates[clientID] = append(recent, now)
		ratesMu.Unlock()

		var snap requiredExportSnapshot
		offset := 0
		token := r.URL.Query().Get("page_token")
		continuation := token != ""
		if token != "" {
			parts := strings.Split(token, ".")
			if len(parts) != 2 {
				invalidRequiredExportToken(w)
				return
			}
			var err error
			offset, err = strconv.Atoi(parts[1])
			snapshotsMu.Lock()
			var ok bool
			snap, ok = snapshots[parts[0]]
			snapshotsMu.Unlock()
			if err != nil || offset < 1 || !ok || snap.client != clientID || snap.entity != entity || snap.since != since || snap.queryBinding != queryBinding || snap.scopeBinding != scopeBinding || snap.pageSize != pageSize || offset >= len(snap.items) || strconv.Itoa(offset) != parts[1] {
				invalidRequiredExportToken(w)
				return
			}
		} else {
			// DATA work-order 13.5-13.16: capture immutable rows before auditing
			// this read, so its audit record cannot enter the same export.
			s.mu.Lock()
			scopeActor, scopeBinding, scopeOK = rptIntegrationScopeLocked(s, clientID)
			if !scopeOK {
				s.mu.Unlock()
				apiError(w, 403, "FORBIDDEN", "integration record authority revoked", false)
				return
			}
			snap = requiredExportSnapshot{client: clientID, entity: entity, since: since, queryBinding: queryBinding, scopeBinding: scopeBinding, pageSize: pageSize, created: now, items: rptIntegrationFilterRows(rptIntegrationRowsLocked(s, scopeActor, entity, sinceAt), filters, entity)}
			s.recordLocked(clientID, entity, "export.read", sysRequestAuditMetadata(w, r, map[string]string{"entity": entity, "page_size": strconv.Itoa(pageSize), "updated_since": since, "row_count": strconv.Itoa(min(pageSize, len(snap.items))), "instant": now.Format(time.RFC3339), "entity_type": "export", "after_values": sysAuditSnapshot(map[string]any{"entity": entity, "page_size": pageSize, "updated_since": since, "row_count": min(pageSize, len(snap.items))})}))
			s.mu.Unlock()
		}
		s.mu.Lock()
		_, currentScope, currentOK := rptIntegrationScopeLocked(s, clientID)
		s.mu.Unlock()
		if !currentOK {
			apiError(w, 403, "FORBIDDEN", "integration record authority revoked", false)
			return
		}
		if currentScope != snap.scopeBinding {
			invalidRequiredExportToken(w)
			return
		}
		end := min(offset+pageSize, len(snap.items))
		items := snap.items[offset:end]
		if items == nil {
			items = []map[string]any{}
		}
		var next any
		if end < len(snap.items) {
			if token == "" {
				secret := make([]byte, 24)
				if _, err := rand.Read(secret); err != nil {
					jsonResponse(w, http.StatusInternalServerError, map[string]any{"error": "INTERNAL_ERROR", "retryable": true})
					return
				}
				key := base64.RawURLEncoding.EncodeToString(secret)
				snapshotsMu.Lock()
				for existing, older := range snapshots {
					if now.Sub(older.created) > 24*time.Hour {
						delete(snapshots, existing)
					}
				}
				if len(snapshots) >= 1000 {
					var oldestKey string
					var oldest time.Time
					for existing, older := range snapshots {
						if oldestKey == "" || older.created.Before(oldest) {
							oldestKey, oldest = existing, older.created
						}
					}
					delete(snapshots, oldestKey)
				}
				snapshots[key] = snap
				snapshotsMu.Unlock()
				token = key + ".0"
			}
			key := strings.Split(token, ".")[0]
			next = key + "." + strconv.Itoa(end)
		}
		if continuation {
			// Each successful continuation is itself an audited export request.
			s.mu.Lock()
			s.recordLocked(clientID, entity, "export.read", sysRequestAuditMetadata(w, r, map[string]string{"entity": entity, "page_size": strconv.Itoa(pageSize), "updated_since": since, "row_count": strconv.Itoa(len(items)), "instant": now.Format(time.RFC3339), "entity_type": "export", "after_values": sysAuditSnapshot(map[string]any{"entity": entity, "page_size": pageSize, "updated_since": since, "row_count": len(items)})}))
			s.mu.Unlock()
		}
		jsonResponse(w, http.StatusOK, map[string]any{"items": items, "next_page_token": next, "generated_at": now.Format(time.RFC3339)})
	})
}

func invalidRequiredExportToken(w http.ResponseWriter) {
	jsonResponse(w, http.StatusBadRequest, map[string]any{"error": "INVALID_PAGE_TOKEN", "retryable": false})
}

func requiredExportRowsLocked(s *state, entity string, since time.Time) []map[string]any {
	if entity == "service-requests" {
		out := []map[string]any{}
		for _, row := range rptCityRequestRowsLocked(s, "") {
			if requiredExportAtOrAfter(fmt.Sprint(row["updated_at"]), since) {
				out = append(out, row)
			}
		}
		return out
	}
	if entity == "constituents" {
		out := []map[string]any{}
		for _, row := range requiredExportRowsLocked(s, "accounts", since) {
			if row["actor_type"] == "constituent" {
				out = append(out, row)
			}
		}
		return out
	}
	rows := make([]map[string]any, 0)
	if entity == "accounts" {
		for email, account := range s.users {
			created := account.CreatedAt
			if created == "" {
				created = "1970-01-01T00:00:00Z"
			}
			updated := account.UpdatedAt
			if updated == "" {
				updated = created
			}
			if !requiredExportAtOrAfter(updated, since) {
				continue
			}
			id := account.ID
			if id == "" {
				hash := sha256.Sum256([]byte(strings.ToLower(email)))
				id = hex.EncodeToString(hash[:16])
			}
			actorType := account.ActorType
			if actorType != "constituent" {
				actorType = "staff"
			}
			roles := make([]string, 0, len(s.roles[email]))
			for role, granted := range s.roles[email] {
				if granted {
					roles = append(roles, role)
				}
			}
			sort.Strings(roles)
			departments, districts := []string{}, []string{}
			if actorType == "staff" {
				departments = append(departments, account.DepartmentCodes...)
				if len(departments) == 0 && account.Department != "" {
					departments = append(departments, account.Department)
				}
				districts = append(districts, account.DistrictCodes...)
				sort.Strings(departments)
				sort.Strings(districts)
			}
			var category, optOut, login any
			if actorType == "constituent" {
				category, optOut = account.ContactCategory, account.EmailOptOut
			}
			if account.LoginIdentifier != "" {
				login = account.LoginIdentifier
			}
			language := account.PreferredLanguage
			if language == "" {
				language = "EN"
			}
			rows = append(rows, map[string]any{"account_id": id, "actor_type": actorType, "login_identifier": login, "email": account.Email, "display_name": account.DisplayName, "preferred_language": language, "active": account.Active, "roles": roles, "department_codes": departments, "district_codes": districts, "contact_category": category, "email_opt_out": optOut, "created_at": created, "updated_at": updated})
		}
		sort.Slice(rows, func(i, j int) bool { return rows[i]["account_id"].(string) < rows[j]["account_id"].(string) })
		return rows
	}
	for index, event := range s.audit {
		if !requiredExportAtOrAfter(event.Time, since) {
			continue
		}
		actorType := "system"
		if event.Actor != "" {
			actorType = "staff"
			if _, ok := s.integrationClients[event.Actor]; ok {
				actorType = "integration_client"
			} else if user, ok := s.users[event.Actor]; ok && user.ActorType == "constituent" {
				actorType = "constituent"
			}
		}
		var actorID any
		if event.Actor != "" {
			actorID = event.Actor
			if account, ok := s.users[event.Actor]; ok && account.ID != "" {
				actorID = account.ID
			}
		}
		channel := event.Metadata["source_channel"]
		if channel == "" {
			channel = "api"
		}
		object, actorID := rptTombstoneAuditProjection(s, event, actorID)
		rows = append(rows, map[string]any{"event_id": fmt.Sprintf("AE-%012d", index+1), "entity_type": event.Metadata["entity_type"], "entity_id": object, "event_type": event.Action, "actor_type": actorType, "actor_id": actorID, "occurred_at": event.Time, "source_channel": channel, "correlation_id": event.Metadata["correlation_id"], "before_values": sysExportSafeValues(event.Metadata["before_values"]), "after_values": sysExportSafeValues(event.Metadata["after_values"])})
	}
	return rows // append index yields event_id ascending.
}

func requiredExportAtOrAfter(value string, since time.Time) bool {
	if since.IsZero() {
		return true
	}
	instant, err := time.Parse(time.RFC3339, value)
	return err == nil && !instant.Before(since)
}
