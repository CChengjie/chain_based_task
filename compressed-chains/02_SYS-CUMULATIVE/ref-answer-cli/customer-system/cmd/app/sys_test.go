package main

import (
	"archive/zip"
	"bytes"
	"encoding/csv"
	"encoding/json"
	"io"
	"mime/multipart"
	"net/http"
	"net/http/httptest"
	"net/textproto"
	"strings"
	"testing"
	"time"
)

const testPassword = "Example-Password-123!"

func testSystem(t *testing.T) (*state, *Data, http.Handler) {
	t.Helper()
	s := &state{config: config{BaseURL: "http://localhost", Extra: map[string]string{"SEED_STAFF_PASSWORD": testPassword, "MAIL_SENDER": "noreply@city.example", "OIDC_ISSUER_URL": "http://localhost:1", "SAML_METADATA_URL": "http://localhost:1/metadata"}}}
	d := newData(s.config)
	m := http.NewServeMux()
	registerSYS(s, m)
	// Exercise production dispatch with in-memory transaction fixture.
	h := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		_, pattern := m.Handler(r)
		_ = pattern
		// ServeMux sets PathValue only while dispatching; route independently here.
		route := http.NewServeMux()
		for _, path := range []string{"/api/v1/session", "/api/v1/accounts", "/api/v1/account/{operation}", "/api/v1/auth/password-reset/{operation}", "/api/v1/auth/account-link/{operation}", "/api/v1/admin/accounts", "/api/v1/admin/accounts/{id}", "/api/v1/admin/branding", "/api/v1/admin/branding/{operation}", "/api/v1/admin/content/{key}", "/api/v1/admin/content/{key}/{operation}", "/api/v1/admin/help/{key}", "/api/v1/admin/help/{key}/{operation}", "/api/v1/public/branding", "/api/v1/public/help/{key}", "/api/v1/public/content/{key}", "/api/v1/public/vocabularies", "/api/v1/preferences/language", "/api/v1/staff/audit-events", "/api/v1/staff/audit-events/{id}", "/api/v1/staff/audit-events/export", "/api/v1/staff/contact-email-export", "/api/v1/staff/mail", "/api/v1/staff/mail/{id}", "/api/v1/portal/attachments", "/api/v1/attachments/{id}"} {
			route.HandleFunc(path, func(w http.ResponseWriter, r *http.Request) { s.dispatch(d, w, r) })
		}
		route.ServeHTTP(w, r)
	})
	return s, d, h
}
func call(t *testing.T, h http.Handler, method, path string, body any, cookie *http.Cookie, headers map[string]string) *httptest.ResponseRecorder {
	t.Helper()
	var reader io.Reader
	if body != nil {
		b, e := json.Marshal(body)
		if e != nil {
			t.Fatal(e)
		}
		reader = bytes.NewReader(b)
	}
	r := httptest.NewRequest(method, path, reader)
	if cookie != nil {
		r.AddCookie(cookie)
	}
	for k, v := range headers {
		r.Header.Set(k, v)
	}
	r.Header.Set("X-Request-Id", "test-correlation")
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w
}
func obj(t *testing.T, w *httptest.ResponseRecorder) object {
	t.Helper()
	o := object{}
	if e := json.Unmarshal(w.Body.Bytes(), &o); e != nil {
		t.Fatalf("non JSON %d: %s", w.Code, w.Body.String())
	}
	return o
}
func status(t *testing.T, w *httptest.ResponseRecorder, want int) {
	t.Helper()
	if w.Code != want {
		t.Fatalf("status %d want %d: %s", w.Code, want, w.Body.String())
	}
}
func login(t *testing.T, h http.Handler, name string) *http.Cookie {
	t.Helper()
	w := call(t, h, "POST", "/api/v1/session", object{"login_identifier": name, "password": testPassword}, nil, nil)
	status(t, w, 200)
	for _, c := range w.Result().Cookies() {
		if c.Name == "city311_session" {
			return c
		}
	}
	t.Fatal("missing session")
	return nil
}
func TestSYSAccountsSessionLifecycle(t *testing.T) {
	_, d, h := testSystem(t)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, nil, nil), 401)
	c := login(t, h, "STREETS.AGENT")
	a := d.findLogin("streets.agent")
	if c.Value == a.ID || strings.Contains(c.Value, a.Login) || !c.HttpOnly || c.Path != "/" {
		t.Fatal("unsafe cookie")
	}
	second := login(t, h, "streets.agent@city.example")
	w := call(t, h, "POST", "/api/v1/account/password", object{"current_password": testPassword, "new_password": "Changed-Password-123!"}, c, nil)
	status(t, w, 200)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, c, nil), 200)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, second, nil), 401)
	status(t, call(t, h, "POST", "/api/v1/session", object{"login_identifier": a.Login, "password": testPassword}, nil, nil), 401)
	a.Active = false
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, c, nil), 401)
	a.Active = true
	a.Password = passwordHash(testPassword)
	c = login(t, h, a.Login)
	ss := d.Sessions[digest(c.Value)]
	ss.Used = time.Now().Add(-31 * time.Minute)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, c, nil), 401)
	c = login(t, h, a.Login)
	d.Sessions[digest(c.Value)].Created = time.Now().Add(-9 * time.Hour)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, c, nil), 401)
	c = login(t, h, a.Login)
	second = login(t, h, a.Login)
	status(t, call(t, h, "DELETE", "/api/v1/session", nil, c, nil), 200)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, second, nil), 200)
}
func TestSYSPasswordRegistrationAndProfile(t *testing.T) {
	_, d, h := testSystem(t)
	for _, tc := range []struct{ p, code string }{{"A1!", "TOO_SHORT"}, {strings.Repeat("a", 129), "TOO_LONG"}, {strings.Repeat("a", 12), "INVALID_VALUE"}, {"ValidPassword123", ""}, {strings.Repeat("a", 125) + "A1!", ""}} {
		if got := passwordCode(tc.p); got != tc.code {
			t.Fatalf("policy: %s != %s", got, tc.code)
		}
	}
	body := object{"email": "new@resident.example", "login_identifier": "New.Person", "display_name": "New Person", "password": testPassword}
	status(t, call(t, h, "POST", "/api/v1/accounts", body, nil, nil), 202)
	n := len(d.Accounts)
	status(t, call(t, h, "POST", "/api/v1/accounts", body, nil, nil), 202)
	if len(d.Accounts) != n {
		t.Fatal("duplicate")
	}
	c := login(t, h, "new.person")
	status(t, call(t, h, "PATCH", "/api/v1/account/profile", object{"display_name": "Updated", "email_opt_out": true}, c, nil), 200)
	status(t, call(t, h, "PATCH", "/api/v1/account/profile", object{"login_identifier": "renamed"}, c, nil), 422)
	if d.findLogin("new.person").Name != "Updated" {
		t.Fatal("partial update")
	}
	second := login(t, h, "new.person")
	status(t, call(t, h, "POST", "/api/v1/account/login-identifier", object{"login_identifier": "streets.agent", "current_password": testPassword}, c, nil), 422)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, second, nil), 200)
	status(t, call(t, h, "POST", "/api/v1/account/login-identifier", object{"login_identifier": "NEW.RENAMED", "current_password": testPassword}, c, nil), 200)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, second, nil), 401)
	if d.findLogin("new.renamed") == nil || len(d.Mail) != 1 {
		t.Fatal("rename/security mail")
	}
	status(t, call(t, h, "PATCH", "/api/v1/preferences/language", object{"language": "VI"}, c, nil), 200)
	if d.findLogin("new.renamed").Language != "VI" {
		t.Fatal("language not saved")
	}
	w := call(t, h, "GET", "/api/v1/public/help/report_creation", nil, c, nil)
	o := obj(t, w)
	if o["language"] != "VI" || o["content_language"] != "EN" {
		t.Fatal("fallback")
	}
}
func TestSYSResetTokens(t *testing.T) {
	_, d, h := testSystem(t)
	c := login(t, h, "rosa.alvarez")
	for _, email := range []string{"unknown@example.test", "rosa.alvarez@resident.example"} {
		status(t, call(t, h, "POST", "/api/v1/auth/password-reset/request", object{"email": email}, nil, nil), 202)
	}
	if len(d.Mail) != 1 {
		t.Fatal("reset message count")
	}
	token := ""
	for _, m := range d.Mail {
		body := str(m.Message, "text_body")
		token = strings.Split(body, "token=")[1]
	}
	status(t, call(t, h, "POST", "/api/v1/auth/password-reset/confirm", object{"token": token, "new_password": "New-Password-456!"}, nil, nil), 200)
	status(t, call(t, h, "GET", "/api/v1/account/profile", nil, c, nil), 401)
	status(t, call(t, h, "POST", "/api/v1/auth/password-reset/confirm", object{"token": token, "new_password": testPassword}, nil, nil), 422)
	if len(d.Mail) != 2 {
		t.Fatal("reset completion notification missing")
	}
	status(t, call(t, h, "POST", "/api/v1/auth/password-reset/request", object{"email": "rosa.alvarez@resident.example"}, nil, nil), 202)
	for k, v := range d.Tokens {
		if v.Provider == "reset" {
			v.Expires = time.Now().Add(-time.Minute)
			d.Tokens[k] = v
		}
	}
	for _, m := range d.Mail {
		if str(m.Message, "template_key") == "account.password_reset.request" {
			candidate := strings.Split(str(m.Message, "text_body"), "token=")[1]
			if _, ok := d.Tokens[digest(candidate)]; ok {
				token = candidate
			}
		}
	}
	w := call(t, h, "POST", "/api/v1/auth/password-reset/confirm", object{"token": token, "new_password": testPassword}, nil, nil)
	status(t, w, 422)
	if obj(t, w)["error"] != "EXPIRED_RESET_TOKEN" {
		t.Fatal("expiry code")
	}
}
func TestSYSContentAuthorizationConcurrencyAndRollback(t *testing.T) {
	_, d, h := testSystem(t)
	admin := login(t, h, "platform.admin")
	agent := login(t, h, "streets.agent")
	status(t, call(t, h, "GET", "/api/v1/admin/branding", nil, agent, nil), 403)
	status(t, call(t, h, "GET", "/api/v1/public/branding", nil, nil, nil), 404)
	status(t, call(t, h, "POST", "/api/v1/admin/branding/publish", nil, admin, nil), 428)
	status(t, call(t, h, "POST", "/api/v1/admin/branding/publish", nil, admin, map[string]string{"If-Match": `"8"`}), 409)
	status(t, call(t, h, "POST", "/api/v1/admin/branding/rollback", nil, admin, map[string]string{"If-Match": `"1"`}), 422)
	status(t, call(t, h, "POST", "/api/v1/admin/branding/publish", nil, admin, map[string]string{"If-Match": `"1"`}), 200)
	old := str(d.Records["BRANDING:"].Published, "public_header")
	status(t, call(t, h, "PATCH", "/api/v1/admin/branding", object{"public_header": "Updated header"}, admin, map[string]string{"If-Match": `"2"`}), 200)
	if str(d.Records["BRANDING:"].Published, "public_header") != old {
		t.Fatal("draft leaked")
	}
	w := call(t, h, "POST", "/api/v1/admin/branding/preview", nil, admin, nil)
	status(t, w, 200)
	if integer(obj(t, w)["preview_version"]) != 4 {
		t.Fatal("preview version")
	}
	status(t, call(t, h, "POST", "/api/v1/admin/branding/publish", nil, admin, map[string]string{"If-Match": `"3"`}), 200)
	status(t, call(t, h, "POST", "/api/v1/admin/branding/rollback", nil, admin, map[string]string{"If-Match": `"4"`}), 200)
	if str(d.Records["BRANDING:"].Published, "public_header") != old {
		t.Fatal("rollback state")
	}
}
func TestSYSScopeAndCSV(t *testing.T) {
	_, d, h := testSystem(t)
	admin := login(t, h, "platform.admin")
	agent := login(t, h, "streets.agent")
	designer := login(t, h, "workflow.designer")
	status(t, call(t, h, "GET", "/api/v1/staff/audit-events", nil, designer, nil), 403)
	w := call(t, h, "GET", "/api/v1/staff/audit-events?page_size=1", nil, agent, nil)
	status(t, w, 200)
	for _, raw := range obj(t, w)["items"].([]any) {
		e := raw.(map[string]any)
		if !auditVisible(d.findLogin("streets.agent"), e) {
			t.Fatal("scope leak")
		}
	}
	status(t, call(t, h, "GET", "/api/v1/staff/audit-events?page_size=101", nil, admin, nil), 422)
	status(t, call(t, h, "POST", "/api/v1/staff/contact-email-export", nil, agent, nil), 403)
	w = call(t, h, "POST", "/api/v1/staff/contact-email-export", nil, admin, nil)
	status(t, w, 200)
	if !strings.HasSuffix(w.Body.String(), "\r\n") || strings.Contains(w.Body.String(), "linh.tran") {
		t.Fatal("CSV boundary")
	}
	records, e := csv.NewReader(strings.NewReader(w.Body.String())).ReadAll()
	if e != nil || len(records) != 2 || strings.Join(records[0], ",") != "email,display_name,contact_category,preferred_language" {
		t.Fatal("CSV columns")
	}
	w = call(t, h, "POST", "/api/v1/staff/audit-events/export", nil, admin, nil)
	status(t, w, 200)
	if strings.Contains(w.Body.String(), "password_hash") {
		t.Fatal("secret in audit")
	}
}
func TestSYSMailIdempotencyAndSanitization(t *testing.T) {
	_, d, h := testSystem(t)
	agent := login(t, h, "streets.agent")
	other := login(t, h, "streets.supervisor")
	body := object{"subject": "Hello", "recipients": []string{"recipient@city.example"}, "text_body": "Text", "html_body": `<p onclick="bad()">Hi<script>alert(1)</script><a href="javascript:bad()">link</a><strong>Yes</strong></p>`}
	w := call(t, h, "POST", "/api/v1/staff/mail/preview", body, agent, nil)
	status(t, w, 200)
	html := str(obj(t, w), "html_body")
	if strings.Contains(html, "onclick") || strings.Contains(html, "<script") || strings.Contains(html, "javascript:") || !strings.Contains(html, "alert(1)") {
		t.Fatal("sanitization")
	}
	if len(d.Mail) != 0 {
		t.Fatal("preview sent")
	}
	status(t, call(t, h, "POST", "/api/v1/staff/mail", body, agent, nil), 422)
	headers := map[string]string{"Idempotency-Key": "once"}
	status(t, call(t, h, "POST", "/api/v1/staff/mail", body, agent, headers), 202)
	status(t, call(t, h, "POST", "/api/v1/staff/mail", body, agent, headers), 202)
	status(t, call(t, h, "POST", "/api/v1/staff/mail", body, other, headers), 409)
	if len(d.Mail) != 1 {
		t.Fatal("duplicate send")
	}
}
func TestSYSAttachmentValidationAndReauthorization(t *testing.T) {
	_, d, h := testSystem(t)
	owner := login(t, h, "rosa.alvarez")
	other := login(t, h, "linh.tran")
	upload := func(name, media string, data []byte, c *http.Cookie) *httptest.ResponseRecorder {
		var b bytes.Buffer
		m := multipart.NewWriter(&b)
		header := textproto.MIMEHeader{}
		header.Set("Content-Disposition", `form-data; name="file"; filename="`+name+`"`)
		header.Set("Content-Type", media)
		part, _ := m.CreatePart(header)
		part.Write(data)
		m.Close()
		r := httptest.NewRequest("POST", "/api/v1/portal/attachments", &b)
		r.Header.Set("Content-Type", m.FormDataContentType())
		if c != nil {
			r.AddCookie(c)
		}
		w := httptest.NewRecorder()
		h.ServeHTTP(w, r)
		return w
	}
	status(t, upload("x.exe", "application/octet-stream", []byte("x"), owner), 422)
	if len(d.Attachments) != 0 {
		t.Fatal("rejected stored")
	}
	w := upload("note.txt", "text/plain", []byte("private content"), owner)
	status(t, w, 201)
	id := str(obj(t, w), "attachment_id")
	status(t, call(t, h, "GET", "/api/v1/attachments/"+id, nil, other, nil), 403)
	status(t, call(t, h, "GET", "/api/v1/attachments/"+id, nil, owner, nil), 200)
	d.findLogin("rosa.alvarez").Active = false
	status(t, call(t, h, "GET", "/api/v1/attachments/"+id, nil, owner, nil), 401)
	w = upload("anon.txt", "text/plain", []byte("anonymous"), nil)
	status(t, w, 201)
	id = str(obj(t, w), "attachment_id")
	status(t, call(t, h, "GET", "/api/v1/attachments/"+id, nil, other, nil), 401)
	status(t, upload("large.txt", "text/plain", bytes.Repeat([]byte("x"), (10<<20)+1), nil), 422)
}
func TestSYSFederatedBindingAndRejection(t *testing.T) {
	s, d, h := testSystem(t)
	r := httptest.NewRequest("GET", "/api/v1/auth/oidc/callback", nil)
	claims := object{"actor_type": "staff", "email": "publicworks.manager@city.example", "name": "Manager", "roles": []string{"department_manager"}, "department_codes": []string{"PUBLIC_WORKS"}, "district_codes": []string{"NORTH"}}
	w := httptest.NewRecorder()
	n := len(d.Accounts)
	s.federated(d, w, r, "oidc", "subject-one", claims)
	status(t, w, 200)
	o := obj(t, w)
	if o["link_pending"] != true || len(w.Result().Cookies()) != 0 || len(d.Accounts) != n {
		t.Fatal("implicit link")
	}
	token := str(o, "link_token")
	status(t, call(t, h, "POST", "/api/v1/auth/account-link/confirm", object{"link_token": token}, nil, nil), 200)
	status(t, call(t, h, "POST", "/api/v1/auth/account-link/confirm", object{"link_token": token}, nil, nil), 422)
	if len(d.Accounts) != n {
		t.Fatal("duplicate federated account")
	}
	claims["actor_type"] = "invalid"
	w = httptest.NewRecorder()
	s.federated(d, w, r, "oidc", "bad-subject", claims)
	status(t, w, 401)
	if len(d.Accounts) != n {
		t.Fatal("invalid assertion mutation")
	}
}

func TestSYSAllActiveConfigurationInputs(t *testing.T) {
	values := map[string]string{"APP_BASE_URL": "http://localhost:8080", "HTTP_ADDR": ":8080", "DATABASE_URL": "postgres://u:p@localhost/db", "LOG_LEVEL": "info", "HTTP_METRICS": "true", "HTTP_METRICS_NAME": "city311", "HTTP_METRICS_USERNAME": "metrics", "HTTP_METRICS_PASSWORD": "password", "SESSION_SECRET": strings.Repeat("s", 32), "SEED_STAFF_PASSWORD": testPassword, "MAIL_SMTP_ADDR": "mail.city.example:1025", "MAIL_SMTP_USERNAME": "mail", "MAIL_SMTP_PASSWORD": "password", "MAIL_SENDER": "noreply@city.example", "OIDC_ISSUER_URL": "http://identity.city.example/realm", "OIDC_CLIENT_ID": "client", "OIDC_CLIENT_SECRET": "secret", "SAML_METADATA_URL": "http://identity.city.example/metadata", "SAML_ENTITY_ID": "sp"}
	for k, v := range values {
		t.Setenv(k, v)
	}
	_, bad := loadConfig()
	if len(bad) != 0 {
		t.Fatalf("valid configuration rejected: %v", bad)
	}
	for k, v := range values {
		t.Setenv(k, "")
		_, bad = loadConfig()
		if !contains(bad, k) {
			t.Errorf("missing %s accepted", k)
		}
		t.Setenv(k, v)
	}
	for k, v := range map[string]string{"APP_BASE_URL": "http://u:p@localhost/path?q=x", "HTTP_ADDR": ":0", "DATABASE_URL": "https://host/db", "LOG_LEVEL": "verbose", "HTTP_METRICS": "false", "SESSION_SECRET": "short", "MAIL_SMTP_ADDR": "host:65536", "MAIL_SENDER": "name@evil.example", "OIDC_ISSUER_URL": "file:///tmp/issuer", "SAML_METADATA_URL": "http://user:password@host/metadata"} {
		t.Setenv(k, v)
		_, bad = loadConfig()
		if !contains(bad, k) {
			t.Errorf("malformed %s accepted", k)
		}
		t.Setenv(k, values[k])
	}
}
func TestSYSDynamicAuthorityAndScopedDirectReads(t *testing.T) {
	_, d, h := testSystem(t)
	admin := login(t, h, "platform.admin")
	agent := login(t, h, "streets.agent")
	a := d.findLogin("streets.agent")
	status(t, call(t, h, "GET", "/api/v1/staff/audit-events", nil, agent, nil), 200)
	status(t, call(t, h, "PATCH", "/api/v1/admin/accounts/"+a.ID, object{"roles": []string{"workflow_designer"}}, admin, nil), 200)
	status(t, call(t, h, "GET", "/api/v1/staff/audit-events", nil, agent, nil), 403)
	status(t, call(t, h, "PATCH", "/api/v1/admin/accounts/"+a.ID, object{"roles": []string{"service_agent"}, "department_codes": []string{"SANITATION"}, "district_codes": []string{"SOUTH"}}, admin, nil), 200)
	for _, event := range d.Audit {
		if contains(list(event["department_codes"]), "STREETS") {
			status(t, call(t, h, "GET", "/api/v1/staff/audit-events/"+str(event, "event_id"), nil, agent, nil), 403)
			break
		}
	}
	status(t, call(t, h, "GET", "/api/v1/staff/audit-events/nonexistent", nil, agent, nil), 404)
}
func TestSYSIdentityOutageAndInvalidAssertionLeaveAccounts(t *testing.T) {
	s, d, _ := testSystem(t)
	before := len(d.Accounts)
	for _, path := range []string{"/api/v1/auth/oidc/start", "/api/v1/auth/saml/start", "/api/v1/auth/oidc/callback?state=bad&code=bad"} {
		r := httptest.NewRequest("GET", path, nil)
		w := httptest.NewRecorder()
		s.auth(d, w, r)
		status(t, w, 503)
		if obj(t, w)["retryable"] != true {
			t.Fatal("outage not retryable")
		}
	}
	if len(d.Accounts) != before || len(d.Sessions) != 0 {
		t.Fatal("identity outage mutated accounts/session")
	}
}
func TestSYSRetriedMailPublicResponseIsStable(t *testing.T) {
	_, d, h := testSystem(t)
	agent := login(t, h, "streets.agent")
	msg := object{"recipients": []string{"x@city.example"}, "subject": "One", "text_body": "Text"}
	headers := map[string]string{"Idempotency-Key": "stable"}
	first := call(t, h, "POST", "/api/v1/staff/mail", msg, agent, headers)
	for _, m := range d.Mail {
		m.State = "ACCEPTED"
		m.Attempts = 1
		m.Outcome = "ACCEPTED"
	}
	replay := call(t, h, "POST", "/api/v1/staff/mail", msg, agent, headers)
	if first.Body.String() != replay.Body.String() {
		t.Fatal("replay changed original response")
	}
}

func TestSYSDeliveryRetryScheduleAndTerminalCodes(t *testing.T) {
	now := time.Now()
	for _, code := range []int{421, 451} {
		m := &Delivery{State: "PENDING", Attempts: 1}
		deliveryResult(m, &textproto.Error{Code: code}, now)
		if m.State != "PENDING" || m.Due.Sub(now) != time.Second {
			t.Fatal("first retry schedule")
		}
		m.Attempts = 2
		deliveryResult(m, &textproto.Error{Code: code}, now)
		if m.State != "PENDING" || m.Due.Sub(now) != 5*time.Second {
			t.Fatal("second retry schedule")
		}
		m.Attempts = 3
		deliveryResult(m, &textproto.Error{Code: code}, now)
		if m.State != "FAILED" || m.Outcome == nil {
			t.Fatal("retry exhaustion")
		}
	}
	for _, code := range []int{550, 553} {
		m := &Delivery{State: "PENDING", Attempts: 1}
		deliveryResult(m, &textproto.Error{Code: code}, now)
		if m.State != "FAILED" {
			t.Fatal("terminal failure retried")
		}
	}
	m := &Delivery{State: "PENDING", Attempts: 1}
	deliveryResult(m, nil, now)
	if m.State != "ACCEPTED" {
		t.Fatal("acceptance not terminal")
	}
}
func TestSYSAuditTimeBoundary(t *testing.T) {
	now := "2026-10-15T01:02:03Z"
	event := "2026-10-15T01:02:03.001Z"
	if !instantBefore(now, event) || instantBefore(event, now) {
		t.Fatal("fractional UTC ordering")
	}
}

func TestSYSAttachmentAllowedTypesAndBoundaries(t *testing.T) {
	_, d, h := testSystem(t)
	upload := func(name, media string, data []byte) *httptest.ResponseRecorder {
		var body bytes.Buffer
		writer := multipart.NewWriter(&body)
		headers := textproto.MIMEHeader{}
		headers.Set("Content-Disposition", "form-data; name=\"file\"; filename=\""+name+"\"")
		headers.Set("Content-Type", media)
		part, _ := writer.CreatePart(headers)
		part.Write(data)
		writer.Close()
		request := httptest.NewRequest("POST", "/api/v1/portal/attachments", &body)
		request.Header.Set("Content-Type", writer.FormDataContentType())
		response := httptest.NewRecorder()
		h.ServeHTTP(response, request)
		return response
	}
	var archive bytes.Buffer
	z := zip.NewWriter(&archive)
	for _, name := range []string{"[Content_Types].xml", "word/document.xml"} {
		part, _ := z.Create(name)
		part.Write([]byte("<document/>"))
	}
	z.Close()
	for _, tc := range []struct {
		media string
		data  []byte
	}{
		{"image/png", []byte{137, 80, 78, 71, 13, 10, 26, 10}},
		{"image/jpeg", []byte{255, 216, 255, 224}},
		{"application/pdf", []byte("%PDF-1.7 document")},
		{"application/vnd.openxmlformats-officedocument.wordprocessingml.document", archive.Bytes()},
		{"text/plain", []byte("Unicode: Thành phố")},
	} {
		status(t, upload("file", tc.media, tc.data), 201)
	}
	status(t, upload(strings.Repeat("a", 120), "text/plain", []byte("ok")), 201)
	n := len(d.Attachments)
	status(t, upload(strings.Repeat("a", 121), "text/plain", []byte("bad")), 422)
	status(t, upload("spoof.png", "image/png", []byte("not an image")), 422)
	status(t, upload("invalid.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", []byte("not a zip")), 422)
	if len(d.Attachments) != n {
		t.Fatal("invalid attachment retained")
	}
	status(t, upload("maximum.txt", "text/plain", bytes.Repeat([]byte("a"), 10<<20)), 201)
}
