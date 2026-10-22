package main

import (
	"context"
	"encoding/json"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"net/textproto"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestMailSanitizesWhileRetainingText(t *testing.T) {
	input := `<p onclick="bad()">Hello<script>keep this text</script><img src=x> <a href="javascript:bad()" title="safe">link</a><table><tr><td colspan="2" style="color:red">cell</td></tr></table></p>`
	result := sanitizeMailHTML(input)
	for _, bad := range []string{"script>", "onclick", "<img", "javascript:", "style="} {
		if strings.Contains(result, bad) {
			t.Fatalf("unsafe HTML %q", result)
		}
	}
	for _, good := range []string{"keep this text", `title="safe"`, `colspan="2"`, "cell"} {
		if !strings.Contains(result, good) {
			t.Fatalf("lost allowed content %q", result)
		}
	}
}

func TestMailIdempotencyAndRead(t *testing.T) {
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	s := sysTestState(t)
	s.users["admin"] = user{ID: "admin-id", Email: "admin", Active: true, Roles: []string{"platform_administrator"}}
	s.users["agent"] = user{ID: "agent-id", Email: "agent", Active: true, Roles: []string{"service_agent"}}
	now := time.Now()
	for _, actor := range []string{"admin", "agent"} {
		s.sessions[actor] = actor
		s.sessionTimes[actor] = sessionLifetime{CreatedAt: now, LastUsed: now}
	}
	mux := http.NewServeMux()
	registerSYSMail(s, mux)
	call := func(method, path, actor, key, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: actor})
		r.Header.Set("Idempotency-Key", key)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	body := `{"recipients":["recipient@city.example"],"subject":"Hello","text_body":"Message"}`
	if w := call("POST", "/api/v1/staff/mail", "admin", "", body); w.Code != 422 {
		t.Fatal(w.Code, w.Body.String())
	}
	first := call("POST", "/api/v1/staff/mail", "admin", "one", body)
	if first.Code != 202 {
		t.Fatal(first.Code, first.Body.String())
	}
	replay := call("POST", "/api/v1/staff/mail", "admin", "one", body)
	if first.Body.String() != replay.Body.String() {
		t.Fatal("replay identity changed")
	}
	for _, w := range []*httptest.ResponseRecorder{call("POST", "/api/v1/staff/mail", "agent", "one", body), call("POST", "/api/v1/staff/mail", "admin", "one", strings.Replace(body, "Message", "Changed", 1))} {
		if w.Code != 409 {
			t.Fatal(w.Code, w.Body.String())
		}
	}
	var accepted map[string]string
	_ = json.Unmarshal(first.Body.Bytes(), &accepted)
	read := call("GET", "/api/v1/staff/mail/"+accepted["delivery_id"], "admin", "", "")
	if read.Code != 200 || !strings.Contains(read.Body.String(), `"delivery_state":"PENDING"`) {
		t.Fatal(read.Code, read.Body.String())
	}
	before := len(s.values)
	preview := call("POST", "/api/v1/staff/mail/preview", "admin", "", body)
	if preview.Code != 200 || !strings.Contains(preview.Body.String(), `"html_body":null`) || len(s.values) != before {
		t.Fatal("preview produced delivery or wrong shape", preview.Body.String())
	}
}

func TestMailRetryClassificationAndSchedule(t *testing.T) {
	for _, test := range []struct {
		code  int
		retry bool
	}{{421, true}, {451, true}, {550, false}, {553, false}} {
		if retryableMailError(&textproto.Error{Code: test.code, Msg: "failure"}) != test.retry {
			t.Fatal(test.code)
		}
	}
	if mailRetryDelay(1) != time.Second || mailRetryDelay(2) != 5*time.Second {
		t.Fatal("wrong retry schedule")
	}
}

func TestMailRetriesAtRealIntervalsAndPersistsFailure(t *testing.T) {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	accepted := make(chan time.Time, 3)
	go func() {
		for {
			connection, err := listener.Accept()
			if err != nil {
				return
			}
			accepted <- time.Now()
			_, _ = io.WriteString(connection, "421 temporarily unavailable\r\n")
			_ = connection.Close()
		}
	}()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SENDER", "noreply@city.example")
	s := sysTestState(t)
	delivery, err := queueMailLocked(s, "actor", mailMessage{Sender: "noreply@city.example", Recipients: []string{"to@city.example"}, Subject: "Test", Text: "Text"})
	if err != nil {
		t.Fatal(err)
	}
	var times []time.Time
	for attempt := 0; attempt < 3; attempt++ {
		processMailDue(s)
		times = append(times, <-accepted)
		stored, _ := readMailLocked(s, delivery.ID)
		if attempt < 2 {
			if stored.State != "PENDING" {
				t.Fatal(stored.State)
			}
			time.Sleep(time.Until(stored.NextAttempt) + 10*time.Millisecond)
		}
	}
	if times[1].Sub(times[0]) < time.Second || times[2].Sub(times[1]) < 5*time.Second {
		t.Fatal("retry interval shortened", times)
	}
	stored, _ := readMailLocked(s, delivery.ID)
	if stored.State != "FAILED" || stored.Attempts != 3 || stored.Outcome != "SMTP_421" {
		t.Fatal(stored)
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = s.dataPath
	reloaded.load()
	stored, ok := readMailLocked(reloaded, delivery.ID)
	if !ok || stored.State != "FAILED" || stored.Key != delivery.Key {
		t.Fatal("failed delivery was lost on restart")
	}
	processMailDue(reloaded)
	select {
	case <-accepted:
		t.Fatal("terminal delivery retried")
	default:
	}
}

func TestMailTerminalReplyStopsRetries(t *testing.T) {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	defer listener.Close()
	go func() {
		connection, err := listener.Accept()
		if err != nil {
			return
		}
		defer connection.Close()
		_, _ = io.WriteString(connection, "550 recipient rejected\r\n")
	}()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	s := sysTestState(t)
	delivery, err := queueMailLocked(s, "actor", mailMessage{})
	if err != nil {
		t.Fatal(err)
	}
	processMailDue(s)
	stored, _ := readMailLocked(s, delivery.ID)
	if stored.State != "FAILED" || stored.Attempts != 1 || stored.Outcome != "SMTP_550" {
		t.Fatal(stored)
	}
}

func TestMailSMTPIntegration(t *testing.T) {
	endpoint := os.Getenv("SYS_MAIL_TEST_OBSERVER")
	if endpoint == "" {
		t.Skip("requires isolated City Mailpit; see DELIVERY-NOTES.md")
	}
	token, err := newSessionToken()
	if err != nil {
		t.Fatal(err)
	}
	recipient := "mail-integration-" + token + "@resident.example"
	html := "<p>Actual TLS delivery</p>"
	message := mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{recipient}, Subject: "City SMTP integration", Text: "Actual TLS delivery", HTML: &html}
	if err = sendMailMessage(context.Background(), message, token); err != nil {
		t.Fatal(err)
	}
	var response struct{ Messages []struct{ ID string } }
	deadline := time.Now().Add(5 * time.Second)
	for time.Now().Before(deadline) {
		result, err := http.Get(endpoint + "/api/v1/search?query=" + url.QueryEscape("to:"+recipient))
		if err != nil {
			t.Fatal(err)
		}
		err = json.NewDecoder(result.Body).Decode(&response)
		result.Body.Close()
		if err != nil {
			t.Fatal(err)
		}
		if len(response.Messages) == 1 {
			return
		}
		time.Sleep(100 * time.Millisecond)
	}
	t.Fatal("City fixture did not receive exactly one message", response)
}

func TestSecurityNotificationLanguageAndSecrecy(t *testing.T) {
	for _, language := range []string{"EN", "ES", "VI", "UNSUPPORTED"} {
		s := sysTestState(t)
		var subject, body string
		s.sendMail = func(_ string, a, b string) error { subject, body = a, b; return nil }
		account := user{Email: "recipient@city.example", PreferredLanguage: language, Password: "never include", PasswordHash: "never include"}
		if err := s.notifySecurity(account, "LOGIN_IDENTIFIER_CHANGED", ""); err != nil {
			t.Fatal(err)
		}
		expected := language
		if language == "UNSUPPORTED" {
			expected = "EN"
		}
		if subject != securityTemplates["account.login_identifier.changed"][expected].subject || strings.Contains(body, "never include") {
			t.Fatal(language, subject, body)
		}
	}
}

func TestMailWorkerRollsBackFailedTerminalSave(t *testing.T) {
	s := sysTestState(t)
	delivery, err := queueMailLocked(s, "actor", mailMessage{})
	if err != nil {
		t.Fatal(err)
	}
	delivery.Attempts = 3
	saveMailLocked(s, delivery)
	before, _ := json.Marshal(s.snapshot())
	bad := filepath.Join(t.TempDir(), "not-a-directory")
	if err = os.WriteFile(bad, []byte("block persistence"), 0600); err != nil {
		t.Fatal(err)
	}
	original := s.dataPath
	s.dataPath = bad
	processMailDue(s)
	after, _ := json.Marshal(s.snapshot())
	if string(before) != string(after) {
		t.Fatal("failed worker commit left partial state in memory")
	}
	s.dataPath = original
	processMailDue(s)
	stored, _ := readMailLocked(s, delivery.ID)
	if stored.State != "FAILED" || s.transactionError != nil {
		t.Fatal("healthy worker retry retained failed transaction", stored, s.transactionError)
	}
}

func TestMailTerminalAuditCommitsWithDelivery(t *testing.T) {
	s := sysTestState(t)
	s.requestID = "mail-request-correlation"
	delivery, err := queueMailLocked(s, "actor", mailMessage{Text: "private notification body"})
	if err != nil {
		t.Fatal(err)
	}
	s.requestID = ""
	before, _ := json.Marshal(s.snapshot())
	delivery.State, delivery.Outcome, delivery.Attempts = "ACCEPTED", "ACCEPTED", 1
	bad := filepath.Join(t.TempDir(), "not-a-directory")
	if err = os.WriteFile(bad, []byte("block persistence"), 0600); err != nil {
		t.Fatal(err)
	}
	original := s.dataPath
	s.dataPath = bad
	if commitMailDeliveryLocked(s, delivery) {
		t.Fatal("failed commit reported success")
	}
	after, _ := json.Marshal(s.snapshot())
	if string(before) != string(after) {
		t.Fatal("failed terminal commit retained delivery or audit changes")
	}
	s.dataPath = original
	if !commitMailDeliveryLocked(s, delivery) {
		t.Fatal(s.transactionError)
	}
	reloaded := sysTestState(t)
	reloaded.dataPath = original
	reloaded.load()
	stored, _ := readMailLocked(reloaded, delivery.ID)
	if stored.State != "ACCEPTED" || len(reloaded.audit) != 1 {
		t.Fatal("delivery and audit did not commit together")
	}
	event := reloaded.audit[0]
	if event.Action != "mail.delivery_outcome" || event.Correlation != "mail-request-correlation" || event.Before["delivery_state"] != "PENDING" || event.After["delivery_state"] != "ACCEPTED" {
		t.Fatal(event)
	}
	data, _ := json.Marshal(event)
	if strings.Contains(string(data), "private notification body") {
		t.Fatal("audit exposed mail body")
	}
}
