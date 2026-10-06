package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATARouteCatalogAuthorizationAndMetadata(t *testing.T) {
	s := sysTestState(t)
	s.ensureState()
	s.users["admin@example.test"] = user{Email: "admin@example.test", ActorType: "platform_administrator", Active: true}
	s.users["resident@example.test"] = user{Email: "resident@example.test", ActorType: "constituent", Active: true}
	for token, actor := range map[string]string{"admin-session": "admin@example.test", "resident-session": "resident@example.test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerDATARoutes(s, mux)
	call := func(token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, "/api/gateway/routes", nil)
		if token != "" {
			r.Header.Set("X-Session", token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for token, status := range map[string]int{"": http.StatusUnauthorized, "resident-session": http.StatusForbidden} {
		w := call(token)
		if w.Code != status || !strings.Contains(w.Body.String(), `"retryable":false`) {
			t.Fatalf("token=%q: status=%d body=%s", token, w.Code, w.Body.String())
		}
	}
	w := call("admin-session")
	if w.Code != http.StatusOK {
		t.Fatalf("admin: status=%d body=%s", w.Code, w.Body.String())
	}
	var body struct {
		Complete bool        `json:"complete"`
		Routes   []dataRoute `json:"routes"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body.Complete || len(body.Routes) == 0 {
		t.Fatalf("catalog: body=%s err=%v", w.Body.String(), err)
	}
	for _, route := range body.Routes {
		if route.Method == "" || !strings.HasPrefix(route.Path, "/") || route.AuthMode == "" || strings.ContainsAny(route.Path, "?&=") {
			t.Fatalf("invalid route metadata: %+v", route)
		}
	}
	for _, forbidden := range []string{"admin-session", "resident-session", "password", "secret", "signing_key"} {
		if strings.Contains(w.Body.String(), forbidden) {
			t.Fatalf("catalog leaked %q", forbidden)
		}
	}
}
