package main

import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"
	"strconv"
	"strings"
)

// DATA resource revisions cover every business change. Existing publication
// version histories keep their original business version numbers unchanged.
type dataVersionTarget struct {
	Model, Key    string
	NativeVersion int
	Administrator bool
	Permission    string
}

func dataReminderProjectionLocked(s *state, reminder map[string]string) map[string]any {
	row := dataObject(reminder)
	record := s.data.Records["reminder/"+reminder["id"]]
	row["version"] = max(1, record.Version)
	row["created_at"], row["updated_at"] = record.CreatedAt, record.UpdatedAt
	return row
}

func dataRequestResourceLocked(s *state, r *http.Request, actor string) (dataVersionTarget, bool) {
	path := r.URL.Path
	if path == "/api/v1/system/roles/grant" || path == "/api/v1/system/roles/revoke" || path == "/api/v1/system/settings" {
		var input struct{ Actor, Key string }
		if r.Body != nil {
			body, err := io.ReadAll(r.Body)
			r.Body = io.NopCloser(bytes.NewReader(body))
			if err == nil {
				_ = json.Unmarshal(body, &input)
			}
		}
		if path == "/api/v1/system/settings" {
			if r.Method == "GET" {
				input.Key = r.URL.Query().Get("key")
			}
			if input.Key != "" {
				return dataVersionTarget{Model: "integration", Key: "legacy-setting/" + input.Key, Administrator: true}, true
			}
		}
		if _, exists := s.users[input.Actor]; exists {
			return dataVersionTarget{Model: "account", Key: input.Actor, Administrator: true}, true
		}
	}

	if path == "/api/v1/account/profile" || path == "/api/v1/account/password" || path == "/api/v1/auth/password/change" || path == "/api/v1/account/login-identifier" || (path == "/api/v1/preferences/language" && actor != "") {
		return dataVersionTarget{Model: "account", Key: actor}, true
	}
	if strings.HasPrefix(path, "/api/v1/system/reminders/") {
		id := strings.TrimPrefix(path, "/api/v1/system/reminders/")
		for _, reminder := range s.reminders {
			if reminder["id"] == id {
				return dataVersionTarget{Model: "reminder", Key: id, Permission: "system.reminders.write"}, true
			}
		}
	}
	if path == "/api/v1/system/calendar/import" && r.Body != nil {
		body, err := io.ReadAll(r.Body)
		r.Body = io.NopCloser(bytes.NewReader(body))
		if err == nil {
			var uid string
			for _, line := range strings.Split(string(body), "\n") {
				if i := strings.IndexByte(line, ':'); i >= 0 && strings.TrimSpace(line[:i]) == "UID" {
					uid = strings.TrimSpace(line[i+1:])
				}
			}
			for _, reminder := range s.reminders {
				if uid != "" && reminder["uid"] == uid {
					return dataVersionTarget{Model: "reminder", Key: reminder["id"], Permission: "system.calendar.write"}, true
				}
			}
		}
	}
	if strings.HasPrefix(path, "/api/v1/admin/accounts/") {
		id := strings.TrimPrefix(path, "/api/v1/admin/accounts/")
		for key, u := range s.users {
			if u.ID == id || key == id || u.LoginIdentifier == id {
				return dataVersionTarget{Model: "account", Key: key, Administrator: true}, true
			}
		}
		return dataVersionTarget{}, false
	}
	if path == "/api/v1/admin/identity" {
		return dataVersionTarget{Model: "integration", Key: "identity", NativeVersion: s.identityConfigurationLocked().Version, Administrator: true}, true
	}
	if strings.HasPrefix(path, "/api/v1/admin/integrations/") {
		parts := strings.Split(strings.TrimPrefix(path, "/api/v1/admin/integrations/"), "/")
		if parts[0] == "mail" || parts[0] == "identity" {
			return dataVersionTarget{Model: "integration", Key: parts[0], Administrator: true}, true
		}
	}
	var kind, key, operation string
	if strings.HasPrefix(path, "/api/v1/admin/branding") {
		kind = "BRANDING"
		operation = strings.TrimPrefix(path, "/api/v1/admin/branding")
	} else {
		for _, group := range []struct{ path, kind string }{{"/api/v1/admin/content/", "CONTENT"}, {"/api/v1/admin/help/", "HELP"}} {
			if strings.HasPrefix(path, group.path) {
				parts := strings.Split(strings.TrimPrefix(path, group.path), "/")
				kind, key = group.kind, parts[0]
				if len(parts) > 1 {
					operation = "/" + strings.Join(parts[1:], "/")
				}
				break
			}
		}
	}
	if kind != "" && operation != "/preview" && operation != "/versions" {
		record, exists := s.content(kind, key)
		if exists {
			return dataVersionTarget{Model: "publication", Key: "content/" + kind + "/" + key, NativeVersion: record.Version, Administrator: true}, true
		}
	}
	return dataVersionTarget{}, false
}
func dataVersionedRoutes(s *state, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if !dataServedRoot(r.URL.Path) {
			next.ServeHTTP(w, r)
			return
		}
		original := r
		defer func() { original.Pattern = r.Pattern }()
		s.mu.Lock()
		actor := dataSessionActorLocked(s, r)
		target, tracked := dataRequestResourceLocked(s, r, actor)
		mutation := r.Method == "POST" || r.Method == "PUT" || r.Method == "PATCH" || r.Method == "DELETE"
		if tracked {
			if actor == "" {
				s.mu.Unlock()
				apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
				return
			}
			if target.Administrator && !s.hasRole(actor, "platform_administrator") {
				s.mu.Unlock()
				apiError(w, 403, "FORBIDDEN", "administrator required", false)
				return
			}
			if target.Permission != "" && !s.hasRole(actor, "platform_administrator") && !s.permitted(actor, target.Permission) {
				s.mu.Unlock()
				apiError(w, 403, "FORBIDDEN", "permission required", false)
				return
			}
			if mutation {
				if !dataExpectedVersion(w, r, dataVersionLocked(s, target.Model, target.Key)) {
					s.mu.Unlock()
					return
				}
				if target.NativeVersion > 0 {
					r = r.Clone(r.Context())
					r.Header.Set("If-Match", strconv.Quote(strconv.Itoa(target.NativeVersion)))
				}
			}
		}
		s.mu.Unlock()
		if !tracked {
			next.ServeHTTP(w, r)
			return
		}
		out := &bufferedResponse{header: make(http.Header)}
		next.ServeHTTP(out, r)
		if out.code == 0 {
			out.code = 200
		}
		if out.code < 400 {
			s.mu.Lock()
			err := s.prepareDATARecordsLocked()
			record := s.data.Records[target.Model+"/"+target.Key]
			s.mu.Unlock()
			if err != nil {
				s.mu.Lock()
				s.transactionError = err
				s.mu.Unlock()
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "record unavailable", true)
				return
			}
			var body map[string]any
			if json.Unmarshal(out.body.Bytes(), &body) == nil && body != nil {
				body["version"] = record.Version
				body["created_at"] = record.CreatedAt
				body["updated_at"] = record.UpdatedAt
				out.body.Reset()
				_ = json.NewEncoder(&out.body).Encode(body)
			}
		}
		for key, values := range out.header {
			w.Header()[key] = values
		}
		w.WriteHeader(out.code)
		_, _ = w.Write(out.body.Bytes())
	})
}
