package main

import (
	"encoding/json"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync/atomic"
	"testing"
	"time"
)

func sysMailTestState(t *testing.T) *state {
	return &state{dataPath: t.TempDir(), values: map[string]string{}, users: map[string]user{"admin": {Active: true, ActorType: "platform_administrator"}, "agent": {Active: true, ActorType: "staff"}, "resident": {Active: true, ActorType: "constituent"}}, roles: map[string]map[string]bool{"agent": {"service_agent": true}}, sessions: map[string]string{"admin": "admin", "agent": "agent", "resident": "resident"}, sessionTimes: map[string]sessionLifetime{"admin": {CreatedAt: time.Now(), LastUsed: time.Now()}, "agent": {CreatedAt: time.Now(), LastUsed: time.Now()}, "resident": {CreatedAt: time.Now(), LastUsed: time.Now()}}}
}
func sysMailTestRequest(mux *http.ServeMux, method, path, actor, key, body string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	r.AddCookie(&http.Cookie{Name: "c311_session", Value: actor})
	r.Header.Set("Idempotency-Key", key)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	return w
}
func TestSYSMailPreviewSanitizesWithoutSMTP(t *testing.T) {
	listener, e := net.Listen("tcp", "127.0.0.1:0")
	if e != nil {
		t.Fatal(e)
	}
	defer listener.Close()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SENDER", "city@example.test")
	var count atomic.Int32
	go func() {
		for {
			c, e := listener.Accept()
			if e != nil {
				return
			}
			count.Add(1)
			c.Close()
		}
	}()
	s := sysMailTestState(t)
	mux := http.NewServeMux()
	registerSYSMailAPI(s, mux)
	w := sysMailTestRequest(mux, "POST", "/api/v1/staff/mail/preview", "agent", "", `{"subject":"Hi","recipients":["a@example.test"],"text_body":"body","html_body":"<p onclick='bad'>Hello</p><script>retained</script><a href='javascript:bad'>Link</a>"}`)
	if w.Code != 200 {
		t.Fatal(w.Code, w.Body.String())
	}
	var m sysMailMessage
	_ = json.Unmarshal(w.Body.Bytes(), &m)
	if m.HTML == nil || strings.Contains(*m.HTML, "onclick") || strings.Contains(*m.HTML, "script") || strings.Contains(*m.HTML, "javascript") || !strings.Contains(*m.HTML, "retained") {
		t.Fatal(m.HTML)
	}
	time.Sleep(20 * time.Millisecond)
	if count.Load() != 0 {
		t.Fatal("preview contacted SMTP")
	}
	for _, actor := range []string{"resident", ""} {
		w = sysMailTestRequest(mux, "POST", "/api/v1/staff/mail/preview", actor, "", `{}`)
		if w.Code != 403 && w.Code != 401 {
			t.Fatal(w.Code)
		}
	}
}
func TestSYSMailIdempotencyTerminalSMTPAndPersistence(t *testing.T) {
	listener, e := net.Listen("tcp", "127.0.0.1:0")
	if e != nil {
		t.Fatal(e)
	}
	defer listener.Close()
	var count atomic.Int32
	go func() {
		for {
			c, e := listener.Accept()
			if e != nil {
				return
			}
			count.Add(1)
			_, _ = io.WriteString(c, "550 mailbox unavailable\r\n")
			c.Close()
		}
	}()
	t.Setenv("MAIL_SMTP_ADDR", listener.Addr().String())
	t.Setenv("MAIL_SENDER", "city@example.test")
	s := sysMailTestState(t)
	mux := http.NewServeMux()
	registerSYSMailAPI(s, mux)
	body := `{"subject":"Hi","recipients":["a@example.test"],"text_body":"body"}`
	w := sysMailTestRequest(mux, "POST", "/api/v1/staff/mail", "admin", "one", body)
	if w.Code != 202 {
		t.Fatal(w.Code, w.Body.String())
	}
	var d sysMailDelivery
	_ = json.Unmarshal(w.Body.Bytes(), &d)
	for i := 0; i < 100; i++ {
		s.mu.Lock()
		read := s.sysMailStoreLocked().Deliveries[d.ID]
		s.mu.Unlock()
		if read.State == "FAILED" {
			break
		}
		time.Sleep(10 * time.Millisecond)
	}
	w = sysMailTestRequest(mux, "POST", "/api/v1/staff/mail", "admin", "one", body)
	var replay sysMailDelivery
	_ = json.Unmarshal(w.Body.Bytes(), &replay)
	if replay.ID != d.ID || replay.Key != d.Key || replay.State != "FAILED" || replay.Attempts != 1 || count.Load() != 1 {
		t.Fatal(replay, count.Load())
	}
	w = sysMailTestRequest(mux, "POST", "/api/v1/staff/mail", "agent", "one", body)
	if w.Code != 409 {
		t.Fatal(w.Code)
	}
	w = sysMailTestRequest(mux, "POST", "/api/v1/staff/mail", "admin", "one", strings.Replace(body, `"text_body":"body"`, `"text_body":"changed"`, 1))
	if w.Code != 409 {
		t.Fatal(w.Code)
	}
	s.mu.Lock()
	raw := s.values["sys.mail.deliveries"]
	s.mu.Unlock()
	restored := sysMailTestState(t)
	restored.values["sys.mail.deliveries"] = raw
	if restored.sysMailStoreLocked().Deliveries[d.ID].State != "FAILED" {
		t.Fatal("lost persisted failure")
	}
}
