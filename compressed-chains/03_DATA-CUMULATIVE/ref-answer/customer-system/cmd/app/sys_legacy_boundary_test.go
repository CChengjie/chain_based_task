package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestLegacyManagementOperationsRequireAdministrator(t *testing.T) {
	s := sysTestState(t)
	s.users["designer"] = user{ID: "designer-id", Active: true, ActorType: "staff", Roles: []string{"workflow_designer"}}
	s.users["admin"] = user{ID: "admin-id", Active: true, ActorType: "staff", Roles: []string{"platform_administrator"}}
	for _, actor := range []string{"designer", "admin"} {
		s.sessions[actor] = actor
		s.sessionTimes[actor] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	for _, register := range features() {
		register(s, mux)
	}
	handler := productRoutes(s, mux)
	for _, route := range []struct{ method, path string }{
		{"POST", "/api/v1/runtime/sentinel"},
		{"GET", "/api/v1/runtime/sentinel/status"},
		{"POST", "/api/v1/store/migrations"},
		{"POST", "/api/v1/store/transaction"},
		{"POST", "/api/v1/store/transaction/fail"},
		{"POST", "/api/v1/build/codegen"},
		{"POST", "/api/v1/system/expressions/evaluate"},
		{"POST", "/api/v1/system/templates/sanitize"},
		{"GET", "/api/v1/system/applications"},
		{"GET", "/api/v1/system/labels"},
		{"GET", "/api/v1/scim/v2/Users"},
	} {
		for _, actor := range []string{"", "designer", "admin"} {
			t.Run(route.path+"/"+actor, func(t *testing.T) {
				before, _ := json.Marshal(struct {
					Values map[string]string
					Users  map[string]user
					Audit  []auditEvent
				}{s.values, s.users, s.audit})
				r := httptest.NewRequest(route.method, route.path, strings.NewReader(`{"html":"safe"}`))
				if actor != "" {
					r.AddCookie(&http.Cookie{Name: "city311_session", Value: actor})
				}
				w := httptest.NewRecorder()
				handler.ServeHTTP(w, r)
				if actor == "admin" {
					if w.Code == 401 || w.Code == 403 {
						t.Fatalf("administrator denied: %d", w.Code)
					}
					return
				}
				want := 403
				if actor == "" {
					want = 401
				}
				if w.Code != want {
					t.Fatalf("status=%d want=%d", w.Code, want)
				}
				after, _ := json.Marshal(struct {
					Values map[string]string
					Users  map[string]user
					Audit  []auditEvent
				}{s.values, s.users, s.audit})
				if string(before) != string(after) {
					t.Fatal("denied management operation changed product records")
				}
			})
		}
	}
	for _, path := range []string{"/api/v1/public/vocabularies", "/api/v1/public/help/staff_triage", "/api/v1/session"} {
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, httptest.NewRequest("GET", path, nil))
		if w.Code != 200 {
			t.Fatalf("required public read unavailable: %s %d", path, w.Code)
		}
	}
}

func TestPasswordAuditIdentifiesAccountWithoutSecretValues(t *testing.T) {
	for _, legacy := range []bool{false, true} {
		s := sysTestState(t)
		hash, _ := hashPassword("Before-Password-123")
		s.users["owner@example.test"] = user{ID: "opaque-account-id", Email: "owner@example.test", Active: true, PasswordHash: hash}
		s.sessions["owner"] = "owner@example.test"
		s.sessionTimes["owner"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
		mux := http.NewServeMux()
		registerSYSCredentials(s, mux)
		registerSYS02(s, mux)
		path, body := "/api/v1/account/password", `{"current_password":"Before-Password-123","new_password":"After-Password-456"}`
		if legacy {
			path, body = "/api/v1/auth/password/change", `{"CurrentPassword":"Before-Password-123","NewPassword":"After-Password-456"}`
		}
		r := httptest.NewRequest("POST", path, strings.NewReader(body))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "owner"})
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != 200 {
			t.Fatalf("change failed: %d", w.Code)
		}
		if len(s.audit) != 1 || s.audit[0].Object != "opaque-account-id" {
			t.Fatal("password audit does not identify the account record")
		}
		encoded, _ := json.Marshal(s.audit)
		for _, secret := range []string{"Before-Password-123", "After-Password-456", hash} {
			if strings.Contains(string(encoded), secret) {
				t.Fatal("password audit contains a credential")
			}
		}
	}
}

func TestLegacyPermissionMapDoesNotGrantStaffRole(t *testing.T) {
	s := sysTestState(t)
	for _, tc := range []struct {
		role    string
		allowed bool
	}{
		{"constituent", false},
		{"workflow_designer", false},
		{"service_agent", true},
		{"supervisor", true},
		{"department_manager", true},
	} {
		s.users[tc.role] = user{ID: tc.role, Active: true, Roles: []string{tc.role}}
		s.roles[tc.role] = map[string]bool{"system.audit.read": true}
		if got := s.permitted(tc.role, "system.audit.read"); got != tc.allowed {
			t.Errorf("role %s: legacy permission grants authority=%v, want %v", tc.role, got, tc.allowed)
		}
	}
	s.users["combined"] = user{ID: "combined", Active: true, Roles: []string{"workflow_designer", "service_agent"}}
	s.roles["combined"] = map[string]bool{"system.audit.read": true}
	if !s.permitted("combined", "system.audit.read") {
		t.Fatal("separately held staff role was not honored")
	}
}
