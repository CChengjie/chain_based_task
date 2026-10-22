package main

import (
	"encoding/json"
	"fmt"
	"io"
	"mime"
	"net/http"
	"net/mail"
	"reflect"
	"sort"
	"strings"
	"time"
	"unicode/utf8"
)

func readJSON(r *http.Request) (object, bool) {
	media, _, e := mime.ParseMediaType(r.Header.Get("Content-Type"))
	if e != nil || media != "application/json" {
		return nil, false
	}
	b, e := io.ReadAll(r.Body)
	if e != nil || !utf8.Valid(b) {
		return nil, false
	}
	var v object
	e = json.Unmarshal(b, &v)
	return v, e == nil && v != nil
}
func operationPublic(v object) object {
	o := object{}
	for _, k := range []string{"operation_id", "kind", "status", "progress", "result", "error", "created_at", "updated_at"} {
		o[k] = v[k]
	}
	return o
}
func (s *state) acceptImport(doc object, actor string) object {
	id := opaqueID()
	op := object{"operation_id": id, "kind": "IMPORT", "model": "resident_account", "status": "PENDING", "progress": 0, "result": nil, "error": nil, "created_at": nowUTC(), "updated_at": nowUTC(), "actor": actor, "document": doc, "record_count": 0}
	if rows, ok := doc["records"].([]any); ok {
		op["record_count"] = len(rows)
	}
	s.data.Operations[id] = op
	return op
}
func (s *state) executeImport(op object) {
	doc, _ := op["document"].(map[string]any)
	rows, _ := doc["records"].([]any)
	bad := object(nil)
	fail := func(field, code string) {
		if bad == nil {
			bad = object{"error": "VALIDATION_ERROR", "message": "invalid import document", "retryable": false, "errors": []object{{"field": field, "code": code}}}
		}
	}
	if len(doc) != 2 {
		fail("/", "INVALID_VALUE")
	}
	if doc["model"] != "resident_account" {
		fail("/model", "INVALID_VALUE")
	}
	if _, ok := doc["records"].([]any); !ok {
		fail("/records", "INVALID_FORMAT")
	}
	if len(rows) > 10000 {
		fail("/records", "TOO_MANY_ITEMS")
	}
	planned := map[string]user{}
	seen := map[string]bool{}
	logins := map[string]string{}
	for _, u := range s.users {
		if u.LoginIdentifier != "" {
			logins[strings.ToLower(u.LoginIdentifier)] = strings.ToLower(u.Email)
		}
	}
	for i, raw := range rows {
		if bad != nil {
			break
		}
		prefix := fmt.Sprintf("/records/%d", i)
		row, ok := raw.(map[string]any)
		if !ok {
			fail(prefix, "INVALID_FORMAT")
			break
		}
		keys := mapKeys(row)
		sort.Strings(keys)
		for _, k := range keys {
			if !intersect([]string{k}, []string{"email", "login_identifier", "display_name", "contact_category", "preferred_language", "email_opt_out"}) {
				fail(prefix+"/"+strings.ReplaceAll(strings.ReplaceAll(k, "~", "~0"), "/", "~1"), "INVALID_VALUE")
				break
			}
		}
		values := map[string]string{}
		for _, key := range []string{"email", "login_identifier", "display_name", "contact_category"} {
			v, exists := row[key]
			if !exists {
				fail(prefix+"/"+key, "REQUIRED")
				break
			}
			str, ok := v.(string)
			if !ok || strings.TrimSpace(str) == "" {
				fail(prefix+"/"+key, "INVALID_FORMAT")
				break
			}
			values[key] = str
		}
		if bad != nil {
			break
		}
		email := strings.ToLower(values["email"])
		address, e := mail.ParseAddress(email)
		if e != nil || address.Address != email || strings.ContainsAny(email, " \r\n\t") {
			fail(prefix+"/email", "INVALID_FORMAT")
			break
		}
		if seen[email] {
			fail(prefix+"/email", "DUPLICATE")
			break
		}
		seen[email] = true
		old, exists := s.users[email]
		if exists && !old.Imported {
			fail(prefix+"/email", "DUPLICATE")
			break
		}
		login := strings.ToLower(values["login_identifier"])
		if !localIdentifier.MatchString(login) {
			fail(prefix+"/login_identifier", "INVALID_FORMAT")
			break
		}
		if owner, ok := logins[login]; ok && owner != email {
			fail(prefix+"/login_identifier", "DUPLICATE")
			break
		}
		logins[login] = email
		if !validContactCategory(values["contact_category"]) {
			fail(prefix+"/contact_category", "INACTIVE_VALUE")
			break
		}
		language := "EN"
		if v, ok := row["preferred_language"]; ok {
			str, ok := v.(string)
			if !ok {
				fail(prefix+"/preferred_language", "INVALID_FORMAT")
				break
			}
			language = str
			if language != "EN" && language != "ES" && language != "VI" {
				fail(prefix+"/preferred_language", "INVALID_VALUE")
				break
			}
		}
		opt := false
		if v, ok := row["email_opt_out"]; ok {
			var valid bool
			opt, valid = v.(bool)
			if !valid {
				fail(prefix+"/email_opt_out", "INVALID_FORMAT")
				break
			}
		}
		u := old
		if !exists {
			u = user{ID: opaqueID(), Email: email, ActorType: "constituent", Active: true, CreatedAt: nowUTC(), Imported: true, Roles: []string{}, Departments: []string{}, Districts: []string{}}
		}
		u.LoginIdentifier = login
		u.DisplayName = values["display_name"]
		u.ContactCategory = values["contact_category"]
		u.PreferredLanguage = language
		u.EmailOptOut = opt
		planned[email] = u
	}
	if bad != nil {
		op["status"] = "FAILED"
		op["error"] = bad
		op["result"] = nil
	} else {
		changed := 0
		for email, u := range planned {
			if !reflect.DeepEqual(s.users[email], u) {
				s.users[email] = u
				changed++
			}
		}
		op["status"] = "SUCCEEDED"
		op["result"] = object{"record_count": len(rows), "changed_count": changed}
		op["error"] = nil
	}
	op["progress"] = 100
	op["updated_at"] = nowUTC()
	delete(op, "document")
	s.recordLocked(fmt.Sprint(op["actor"]), fmt.Sprint(op["operation_id"]), "import.completed", map[string]string{"model": "resident_account", "record_count": fmt.Sprint(op["record_count"]), "outcome": fmt.Sprint(op["status"])})
}
func startDataWorker(s *state) {
	go func() {
		ticker := time.NewTicker(200 * time.Millisecond)
		defer ticker.Stop()
		for {
			select {
			case <-s.stop:
				return
			case <-ticker.C:
				s.txMu.Lock()
				release, err := s.databaseLease(true)
				if err != nil {
					s.txMu.Unlock()
					continue
				}
				s.mu.Lock()
				if s.ready {
					s.initData()
					for _, op := range s.data.Operations {
						if op["kind"] != "IMPORT" || (op["status"] != "PENDING" && op["status"] != "RUNNING") {
							continue
						}
						before, _ := json.Marshal(s.snapshot())
						s.requestActive = true
						s.currentActor = s.users[fmt.Sprint(op["actor"])].ID
						s.executeImport(op)
						s.requestActive = false
						if e := s.persistLocked(); e != nil {
							var old persistedState
							_ = json.Unmarshal(before, &old)
							s.restore(old)
						}
						s.currentActor = ""
						break
					}
				}
				s.mu.Unlock()
				release()
				s.txMu.Unlock()
			}
		}
	}()
}
