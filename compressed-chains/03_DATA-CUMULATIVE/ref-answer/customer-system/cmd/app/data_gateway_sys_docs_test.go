package main

import (
	"encoding/json"
	"mime"
	"net/http"
	"net/http/httptest"
	"strconv"
	"strings"
	"testing"
	"time"
)

func TestDATASYSHandlerDocumentation(t *testing.T) {
	t.Setenv("APP_BASE_URL", "http://city.test")
	t.Setenv("SESSION_SECRET", "documentation-test-session-secret")
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	t.Setenv("OIDC_ISSUER_URL", "http://identity.city.example/realms/city311")
	t.Setenv("OIDC_CLIENT_ID", "city311")
	t.Setenv("SAML_METADATA_URL", "http://identity.city.example/metadata")
	t.Setenv("SAML_ENTITY_ID", "city311")
	s := sysTestState(t)
	password := "Valid!Password123"
	hash, err := hashPassword(password)
	if err != nil {
		t.Fatal(err)
	}
	for _, actor := range []struct {
		key, kind, role string
	}{{"admin", "staff", "platform_administrator"}, {"resident", "constituent", "constituent"}} {
		email := actor.key + "@example.test"
		s.users[email] = user{ID: actor.key + "-id", Email: email, LoginIdentifier: actor.key, PasswordHash: hash,
			DisplayName: actor.key, ActorType: actor.kind, Active: true, Roles: []string{actor.role},
			Departments: []string{"STREETS"}, Districts: []string{"NORTH"}, PreferredLanguage: "EN", ContactCategory: "RESIDENT", CreatedAt: "2020-01-01T00:00:00Z"}
		s.sessions[actor.key+"-session"] = email
		s.sessionTimes[actor.key+"-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	registerSYSUnknownAPI(mux)
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	handler := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	documentation := mux.documentation()["paths"].(map[string]any)
	call := func(t *testing.T, method, path, body, session string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Origin", "http://city.test")
		r.Header.Set("Idempotency-Key", "documentation-mail-key")
		if session != "" {
			r.AddCookie(&http.Cookie{Name: "city311_session", Value: session})
			r.Header.Set("X-CSRF-Token", dataCSRFToken(session))
		}
		s.mu.Lock()
		if target, tracked := dataRequestResourceLocked(s, r, s.sessions[session]); tracked {
			r.Header.Set("If-Match", strconv.Quote(strconv.Itoa(dataVersionLocked(s, target.Model, target.Key))))
		}
		s.mu.Unlock()
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		if w.Code < 200 || w.Code >= 300 {
			t.Fatalf("normal fixture request %s %s failed: %d %s", method, path, w.Code, w.Body.String())
		}
		return w
	}
	check := func(t *testing.T, method, documentedPath, body string, response *httptest.ResponseRecorder) map[string]any {
		t.Helper()
		operation := documentation[documentedPath].(map[string]any)[strings.ToLower(method)].(map[string]any)
		if body != "" {
			request, exists := operation["requestBody"].(map[string]any)
			if !exists {
				t.Errorf("%s %s accepted an undocumented request body", method, documentedPath)
			} else {
				content := request["content"].(map[string]any)["application/json"].(map[string]any)
				var input any
				if err := json.Unmarshal([]byte(body), &input); err != nil {
					t.Fatal(err)
				}
				assertDATAActualJSONSchema(t, content["schema"].(map[string]any), input)
			}
		}
		var actual map[string]any
		if err := json.Unmarshal(response.Body.Bytes(), &actual); err != nil {
			t.Fatal(err)
		}
		representation, exists := operation["responses"].(map[string]any)[strconv.Itoa(response.Code)].(map[string]any)
		if !exists {
			t.Errorf("%s %s returned undocumented status %d", method, documentedPath, response.Code)
			return actual
		}
		media, _, err := mime.ParseMediaType(response.Header().Get("Content-Type"))
		if err != nil {
			t.Fatal(err)
		}
		content, exists := representation["content"].(map[string]any)[media].(map[string]any)
		if !exists {
			t.Errorf("%s %s returned undocumented media type %s", method, documentedPath, media)
			return actual
		}
		assertDATAActualJSONSchema(t, content["schema"].(map[string]any), actual)
		return actual
	}
	observe := func(name, method, path, documentedPath, body, session string) map[string]any {
		var result map[string]any
		t.Run(name, func(t *testing.T) {
			result = check(t, method, documentedPath, body, call(t, method, path, body, session))
		})
		return result
	}

	observe("registration", "POST", "/api/v1/accounts", "/api/v1/accounts", `{"email":"new@example.test","login_identifier":"newuser","display_name":"New User","password":"Valid!Password123"}`, "")
	for _, actor := range []string{"admin", "resident"} {
		observe(actor+"-profile", "GET", "/api/v1/account/profile", "/api/v1/account/profile", "", actor+"-session")
		observe(actor+"-profile-update", "PATCH", "/api/v1/account/profile", "/api/v1/account/profile", `{"display_name":"Updated Name"}`, actor+"-session")
	}
	observe("account-list", "GET", "/api/v1/admin/accounts", "/api/v1/admin/accounts", "", "admin-session")
	observe("account-detail", "GET", "/api/v1/admin/accounts/resident-id", "/api/v1/admin/accounts/{account_id}", "", "admin-session")
	observe("account-authority-update", "PATCH", "/api/v1/admin/accounts/resident-id", "/api/v1/admin/accounts/{account_id}", `{"active":true}`, "admin-session")
	observe("language-preference", "PATCH", "/api/v1/preferences/language", "/api/v1/preferences/language", `{"language":"VI"}`, "resident-session")
	observe("login-identifier", "POST", "/api/v1/account/login-identifier", "/api/v1/account/login-identifier", `{"current_password":"Valid!Password123","login_identifier":"updatedresident"}`, "resident-session")
	observe("identity-read", "GET", "/api/v1/admin/identity", "/api/v1/admin/identity", "", "admin-session")
	observe("identity-write", "PATCH", "/api/v1/admin/identity", "/api/v1/admin/identity", `{"role_mappings":{"service_agent":"service_agent"}}`, "admin-session")
	observe("identity-rotation", "POST", "/api/v1/admin/integrations/identity/rotate", "/api/v1/admin/integrations/{integration_id}/rotate", "", "admin-session")
	observe("help", "GET", "/api/v1/public/help/staff_triage", "/api/v1/public/help/{help_key}", "", "")
	observe("content-read", "GET", "/api/v1/admin/content/HOME", "/api/v1/admin/content/{key}", "", "admin-session")
	observe("content-draft", "PATCH", "/api/v1/admin/content/HOME", "/api/v1/admin/content/{key}", `{"draft":{"EN":"A published page","ES":"Una página","VI":"Một trang"}}`, "admin-session")
	observe("content-preview", "POST", "/api/v1/admin/content/HOME/preview", "/api/v1/admin/content/{key}/preview", "", "admin-session")
	observe("content-publish", "POST", "/api/v1/admin/content/HOME/publish", "/api/v1/admin/content/{key}/publish", "", "admin-session")
	observe("public-content", "GET", "/api/v1/public/content/HOME", "/api/v1/public/content/{content_key}", "", "")
	observe("branding-publish", "POST", "/api/v1/admin/branding/publish", "/api/v1/admin/branding/publish", "", "admin-session")
	observe("public-branding", "GET", "/api/v1/public/branding", "/api/v1/public/branding", "", "")
	mail := `{"recipients":["recipient@example.test"],"subject":"A notice","text_body":"Notice body","html_body":"<p>Notice body</p>"}`
	observe("mail-preview", "POST", "/api/v1/staff/mail/preview", "/api/v1/staff/mail/preview", mail, "admin-session")
	delivery := observe("mail-send", "POST", "/api/v1/staff/mail", "/api/v1/staff/mail", mail, "admin-session")
	observe("mail-record", "GET", "/api/v1/staff/mail/"+delivery["delivery_id"].(string), "/api/v1/staff/mail/{delivery_key}", "", "admin-session")

	r := attachmentRequest(t, "document.txt", "text/plain", []byte("An actual staged document"), "")
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "resident-session"})
	r.Header.Set("X-CSRF-Token", dataCSRFToken("resident-session"))
	w := httptest.NewRecorder()
	handler.ServeHTTP(w, r)
	if w.Code != 201 {
		t.Fatal("staging fixture failed", w.Code, w.Body.String())
	}
	staged := check(t, "POST", "/api/v1/portal/attachments", "", w)
	resolve, _ := json.Marshal(map[string]any{"attachment_token": staged["attachment_token"]})
	observe("attachment-receipt", "POST", "/api/v1/portal/attachments/resolve", "/api/v1/portal/attachments/resolve", string(resolve), "resident-session")
	observe("attachment-download", "GET", "/api/v1/attachments/"+staged["attachment_id"].(string), "/api/v1/attachments/{attachment_id}", "", "resident-session")
	observe("legacy-attachment-create", "POST", "/api/v1/system/attachments", "/api/v1/system/attachments", `{"id":"legacy-document","name":"legacy.txt","owner":"resident@example.test","media_type":"text/plain","content_base64":"YWJj"}`, "resident-session")
	observe("legacy-attachment-read", "GET", "/api/v1/system/attachments/legacy-document", "/api/v1/system/attachments/{attachment_id}", "", "resident-session")
	if len(s.audit) == 0 {
		t.Fatal("normal business operations emitted no audit record")
	}
	observe("audit-detail", "GET", "/api/v1/staff/audit-events/"+s.audit[len(s.audit)-1].ID, "/api/v1/staff/audit-events/{event_id}", "", "admin-session")
}
