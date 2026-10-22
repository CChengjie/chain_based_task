package main

import (
	"crypto/hmac"
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"os"
	"strings"
)

func csrfToken(session string) string {
	h := hmac.New(sha256.New, []byte(os.Getenv("SESSION_SECRET")))
	h.Write([]byte("csrf:" + session))
	return hex.EncodeToString(h.Sum(nil))
}
func dataGateway(s *state, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		path := r.URL.Path
		if !strings.HasPrefix(path, "/api/") {
			next.ServeHTTP(w, r)
			return
		}
		for _, root := range []string{"system", "compose", "automation", "federation", "discovery"} {
			if path == "/api/"+root || strings.HasPrefix(path, "/api/"+root+"/") {
				apiError(w, 404, "NOT_FOUND", "route not found", false)
				return
			}
		}
		origin := strings.TrimSuffix(os.Getenv("APP_BASE_URL"), "/")
		if r.Header.Get("Origin") == origin && origin != "" {
			w.Header().Set("Access-Control-Allow-Origin", origin)
			w.Header().Set("Access-Control-Allow-Credentials", "true")
			w.Header().Set("Vary", "Origin")
		}
		if r.Method == "OPTIONS" {
			w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
			w.Header().Set("Access-Control-Allow-Headers", "Content-Type, Authorization, X-CSRF-Token, If-Match, X-Request-Id, X-Sink-Signature, X-Sink-Timestamp")
			w.WriteHeader(204)
			return
		}
		bearer := strings.HasPrefix(r.Header.Get("Authorization"), "Bearer ")
		mutation := r.Method == "POST" || r.Method == "PUT" || r.Method == "PATCH" || r.Method == "DELETE"
		if mutation && path != "/api/v1/auth/saml/callback" && !bearer {
			token := sessionToken(r)
			if token != "" {
				s.mu.Lock()
				actor := actorFrom(r, s)
				s.mu.Unlock()
				if actor == "" || !hmac.Equal([]byte(r.Header.Get("X-CSRF-Token")), []byte(csrfToken(token))) {
					apiError(w, 401, "UNAUTHENTICATED", "session csrf token required", false)
					return
				}
			} else if originProtected(path) && r.Header.Get("Origin") != origin {
				apiError(w, 403, "FORBIDDEN", "origin required", false)
				return
			}
		}
		if bearer && !strings.HasPrefix(path, "/api/v1/export/") {
			apiError(w, 401, "UNAUTHENTICATED", "session required", false)
			return
		}
		s.mu.Lock()
		s.initData()
		s.mu.Unlock()
		if needed, roles := legacyAuthority(path); needed {
			s.mu.Lock()
			actor := actorFrom(r, s)
			allowed := actor != "" && (len(roles) == 0 || s.hasRole(actor, roles...))
			s.mu.Unlock()
			if actor == "" {
				apiError(w, 401, "UNAUTHENTICATED", "session required", false)
				return
			}
			if !allowed {
				forbidden(w)
				return
			}
		}
		if s.dataRoute(w, r) {
			return
		}
		// Account resource concurrency is checked after authentication and before the
		// legacy handler. The encompassing transaction serializes check and commit.
		s.mu.Lock()
		actor := actorFrom(r, s)
		target := ""
		if path == "/api/v1/account/profile" || path == "/api/v1/account/password" || path == "/api/v1/auth/password/change" || path == "/api/v1/account/login-identifier" || path == "/api/v1/preferences/language" {
			target = actor
		}
		if strings.HasPrefix(path, "/api/v1/admin/accounts/") && actor != "" && s.hasRole(actor, "platform_administrator") {
			id := strings.TrimPrefix(path, "/api/v1/admin/accounts/")
			for key, u := range s.users {
				if u.ID == id || key == id || u.LoginIdentifier == id {
					target = key
				}
			}
		}
		if mutation && target != "" {
			v := s.users[target].Version
			if v < 1 {
				v = 1
			}
			if !identityExpectedVersion(w, r, v) {
				s.mu.Unlock()
				return
			}
		}
		s.currentActor = s.users[actor].ID
		s.mu.Unlock()
		out := &bufferedResponse{header: make(http.Header)}
		next.ServeHTTP(out, r)
		// Normalize legacy error names at the common error boundary.
		if out.code >= 400 && out.code != 500 && out.code != 502 && out.code != 504 {
			var body object
			if json.Unmarshal(out.body.Bytes(), &body) == nil {
				code, _ := body["error"].(string)
				if code == "INVALID_CREDENTIALS" {
					body["error"] = "UNAUTHENTICATED"
					code = "UNAUTHENTICATED"
				}
				if !stableErrors[code] {
					body["error"] = "VALIDATION_ERROR"
					if out.code == 404 || out.code == 405 {
						body["error"] = "NOT_FOUND"
					}
					if out.code == 401 {
						body["error"] = "UNAUTHENTICATED"
					}
				}
				out.body.Reset()
				_ = json.NewEncoder(&out.body).Encode(body)
			}
		}
		if target != "" && out.code < 400 {
			s.mu.Lock()
			s.syncDataLocked()
			version := s.users[target].Version
			s.mu.Unlock()
			var body object
			if json.Unmarshal(out.body.Bytes(), &body) == nil {
				body["version"] = version
				out.body.Reset()
				_ = json.NewEncoder(&out.body).Encode(body)
			}
		}
		for k, v := range out.header {
			w.Header()[k] = v
		}
		if out.code == 0 {
			out.code = 200
		}
		w.WriteHeader(out.code)
		_, _ = w.Write(out.body.Bytes())
	})
}
func originProtected(p string) bool {
	switch p {
	case "/api/v1/session", "/api/v1/auth/login", "/api/v1/accounts", "/api/v1/account/password-reset/request", "/api/v1/account/password-reset/confirm", "/api/v1/auth/password/reset/request", "/api/v1/auth/password/reset/confirm", "/api/v1/auth/account-link/confirm", "/api/v1/auth/account-link/decline":
		return true
	}
	return strings.Contains(p, "password-reset") || strings.Contains(p, "password/reset")
}

var stableErrors = func() map[string]bool {
	m := map[string]bool{}
	for _, v := range strings.Fields("UNAUTHENTICATED FORBIDDEN NOT_FOUND VALIDATION_ERROR INVALID_STATUS_TRANSITION IDEMPOTENCY_CONFLICT VERSION_CONFLICT EXPECTED_VERSION_REQUIRED INVALID_FILTER INVALID_PAGE_TOKEN RATE_LIMITED INSUFFICIENT_SCOPE INVALID_CLIENT INVALID_TOKEN INVALID_SIGNATURE INVALID_RESET_TOKEN EXPIRED_RESET_TOKEN TEMPORARILY_UNAVAILABLE OPERATION_FAILED") {
		m[v] = true
	}
	return m
}()

//go:embed data_routes.json
var routeDocument []byte

func (s *state) dataRoute(w http.ResponseWriter, r *http.Request) bool {
	p := r.URL.Path
	recognized := p == "/api/docs" || strings.HasPrefix(p, "/api/gateway/") || strings.HasPrefix(p, "/api/v1/export/") || strings.HasPrefix(p, "/api/v1/operations/") || p == "/api/v1/admin/imports" || strings.HasPrefix(p, "/api/v1/admin/integration-clients") || p == "/api/v1/staff/audit-events"
	if !recognized {
		return false
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	s.initData()
	if p == "/api/docs" {
		r.Pattern = "/api/docs"
		if !requireMethod(w, r, "GET") {
			return true
		}
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.Write(routeDocument)
		return true
	}
	if strings.HasPrefix(p, "/api/gateway/sink/") && r.Method == "POST" {
		parts := strings.Split(strings.TrimPrefix(p, "/api/gateway/sink/"), "/")
		if len(parts) != 1 {
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			return true
		}
		r.Pattern = "/api/gateway/sink/{sink_key}"
		s.receiveSink(w, r, parts[0])
		return true
	}
	if strings.HasPrefix(p, "/api/v1/export/") {
		r.Pattern = "/api/v1/export/{entity}"
		if !requireMethod(w, r, "GET") {
			return true
		}
		actor, ok := s.bearer(w, r)
		if ok {
			s.currentActor = actor
			s.exportPage(w, r, strings.TrimPrefix(p, "/api/v1/export/"), actor)
		}
		return true
	}
	roles := []string{"platform_administrator"}
	if p == "/api/v1/staff/audit-events" {
		roles = append(roles, "service_agent", "supervisor", "department_manager")
	}
	if strings.HasPrefix(p, "/api/v1/operations/") {
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "session required", false)
			return true
		}
		r.Pattern = "/api/v1/operations/{operation_id}"
		if !requireMethod(w, r, "GET") {
			return true
		}
		op, exists := s.data.Operations[strings.TrimPrefix(p, "/api/v1/operations/")]
		if !exists {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
		} else if op["actor"] != actor {
			forbidden(w)
		} else {
			jsonResponse(w, 200, operationPublic(op))
		}
		return true
	}
	actor, ok := requireRoleLocked(w, r, s, roles...)
	if !ok {
		return true
	}
	s.currentActor = s.users[actor].ID
	switch {
	case p == "/api/gateway/models":
		r.Pattern = p
		if requireMethod(w, r, "GET") {
			jsonResponse(w, 200, object{"items": declaredModels(), "connection": "postgresql", "field_types": []string{"TEXT", "INTEGER", "DECIMAL", "BOOLEAN", "DATE", "DATETIME", "REFERENCE", "JSON"}})
		}
	case p == "/api/gateway/routes":
		r.Pattern = p
		if requireMethod(w, r, "GET") {
			var doc object
			_ = json.Unmarshal(routeDocument, &doc)
			jsonResponse(w, 200, object{"items": doc["operations"]})
		}
	case p == "/api/gateway/events":
		r.Pattern = p
		if requireMethod(w, r, "GET") {
			s.serveList(w, r, s.data.Events, eventList, actor)
		}
	case p == "/api/v1/staff/audit-events":
		r.Pattern = p
		if requireMethod(w, r, "GET") {
			items := []object{}
			for _, e := range s.audit {
				if s.inScope(actor, e.Departments, e.Districts) {
					items = append(items, auditExport(e))
				}
			}
			s.serveList(w, r, items, auditList, actor)
		}
	case p == "/api/v1/admin/imports":
		r.Pattern = p
		if r.Method == "POST" {
			doc, ok := readJSON(r)
			if !ok {
				dataValidation(w, "/", "INVALID_FORMAT")
				break
			}
			op := s.acceptImport(doc, actor)
			jsonResponse(w, 202, operationPublic(op))
		} else if requireMethod(w, r, "GET") {
			items := []object{}
			for _, v := range s.data.Operations {
				if v["kind"] != "IMPORT" {
					continue
				}
				items = append(items, object{"operation_id": v["operation_id"], "model": v["model"], "status": v["status"], "record_count": v["record_count"], "created_at": v["created_at"]})
			}
			s.serveList(w, r, items, importList, actor)
		}
	case p == "/api/v1/admin/integration-clients":
		r.Pattern = p
		if requireMethod(w, r, "GET") {
			items := []object{}
			for _, v := range s.data.Clients {
				items = append(items, v)
			}
			s.serveList(w, r, items, clientList, actor)
		}
	case strings.HasPrefix(p, "/api/v1/admin/integration-clients/"):
		r.Pattern = "/api/v1/admin/integration-clients/{client_id}/{action}"
		if !requireMethod(w, r, "POST") {
			break
		}
		parts := strings.Split(strings.TrimPrefix(p, "/api/v1/admin/integration-clients/"), "/")
		if len(parts) != 2 || (parts[1] != "revoke" && parts[1] != "reinstate") {
			apiError(w, 404, "NOT_FOUND", "route not found", false)
			break
		}
		client, exists := s.data.Clients[parts[0]]
		if !exists {
			apiError(w, 404, "NOT_FOUND", "client not found", false)
			break
		}
		v := number(client["version"])
		if !identityExpectedVersion(w, r, v) {
			break
		}
		active := parts[1] == "reinstate"
		if client["active"] != active {
			client["active"] = active
			client["version"] = v + 1
			client["updated_at"] = nowUTC()
			s.recordLocked(actor, parts[0], "integration_client."+parts[1], nil)
		}
		jsonResponse(w, 200, client)
	case strings.HasPrefix(p, "/api/gateway/sink/") && strings.HasSuffix(p, "/messages"):
		r.Pattern = "/api/gateway/sink/{sink_key}/messages"
		if !requireMethod(w, r, "GET") {
			break
		}
		if p != "/api/gateway/sink/records-office/messages" {
			apiError(w, 404, "NOT_FOUND", "sink not found", false)
			break
		}
		items := []object{}
		for _, v := range s.data.Receipts {
			items = append(items, receiptPublic(v))
		}
		s.serveList(w, r, items, sinkList, actor)
	default:
		apiError(w, 404, "NOT_FOUND", "route not found", false)
	}
	return true
}

// Authentication and authority precede legacy request decoding as well.
func legacyAuthority(path string) (bool, []string) {
	if strings.HasPrefix(path, "/api/v1/admin/") {
		return true, []string{"platform_administrator"}
	}
	if strings.HasPrefix(path, "/api/v1/staff/") {
		if path == "/api/v1/staff/contact-email-export" || path == "/api/v1/staff/audit-events/export" {
			return true, []string{"department_manager", "platform_administrator"}
		}
		return true, []string{"service_agent", "supervisor", "department_manager", "platform_administrator"}
	}
	switch path {
	case "/api/v1/account/profile", "/api/v1/account/password", "/api/v1/account/login-identifier", "/api/v1/auth/session", "/api/v1/auth/logout", "/api/v1/auth/password/change":
		return true, nil
	case "/api/v1/system/roles/grant", "/api/v1/system/roles/revoke", "/api/v1/system/users", "/api/v1/system/settings", "/api/v1/system/applications", "/api/v1/system/labels", "/api/v1/runtime/sentinel", "/api/v1/runtime/sentinel/status", "/api/v1/store/migrations", "/api/v1/store/transaction", "/api/v1/store/transaction/fail", "/api/v1/build/codegen", "/api/v1/system/expressions/evaluate", "/api/v1/system/templates/sanitize", "/api/v1/scim/v2/Users", "/api/v1/auth/federation/config":
		return true, []string{"platform_administrator"}
	}
	return false, nil
}
