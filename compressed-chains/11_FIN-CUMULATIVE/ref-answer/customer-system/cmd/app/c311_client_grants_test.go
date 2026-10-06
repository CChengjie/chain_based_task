package main

import (
	"net/http"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestC311ClientGrantsUseAdministratorAndLiveSignedToken(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	s.users["grants-admin"] = user{ID: "grants-admin-id", ActorType: "platform_administrator", Active: true}
	s.roles["grants-admin"] = map[string]bool{"platform_administrator": true}
	s.users["grants-staff"] = user{ID: "grants-staff-id", ActorType: "staff", Active: true}
	for _, actor := range []string{"grants-admin", "grants-staff"} {
		s.sessions[actor] = actor
		s.sessionTimes[actor] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	s.integrationClients["city-grants-client"] = integrationClient{ID: "city-grants-client", Active: true, Scopes: []string{"crm.export"}}
	mux := http.NewServeMux()
	registerDATA(s, mux)
	registerDATAClients(s, mux)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city-grants-client", "scope": "crm.export service_requests.write", "exp": time.Now().Add(time.Hour).Unix()})
	call := func(path, body, actor, bearer string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Idempotency-Key", "city-grants-action")
		if actor != "" {
			r.Header.Set("X-Session", actor)
		}
		if bearer != "" {
			r.Header.Set("Authorization", "Bearer "+bearer)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	path := "/api/v1/admin/integration-clients/city-grants-client/grants"
	write := func() *httptest.ResponseRecorder { return call("/api/v1/service-requests", c311Valid, "", token) }
	if denied := write(); denied.Code != 403 {
		t.Fatalf("provider scope must not grant product authority %d %s", denied.Code, denied.Body)
	}
	for _, actor := range []string{"", "grants-staff"} {
		w := call(path, `{"granted_scopes":["service_requests.write"]}`, actor, "")
		expected := 403
		if actor == "" {
			expected = 401
		}
		if w.Code != expected {
			t.Fatalf("grant authority %d %s", w.Code, w.Body)
		}
	}
	w := call(path, `{"granted_scopes":["crm.export","service_requests.write"]}`, "grants-admin", "")
	if w.Code != 200 {
		t.Fatalf("grant %d %s", w.Code, w.Body)
	}
	if created := write(); created.Code != 201 {
		t.Fatalf("live product grant %d %s", created.Code, created.Body)
	}
	before := s.integrationClients["city-grants-client"]
	for _, body := range []string{`{"granted_scopes":["unknown"]}`, `{"granted_scopes":[]}`, `{"granted_scopes":["crm.export","crm.export"]}`} {
		w := call(path, body, "grants-admin", "")
		if w.Code != 422 || !reflect.DeepEqual(before, s.integrationClients[before.ID]) {
			t.Fatalf("invalid grant mutated %d %s", w.Code, w.Body)
		}
	}
	if revoked := call(path, `{"granted_scopes":["crm.export"]}`, "grants-admin", ""); revoked.Code != 200 {
		t.Fatal(revoked.Code, revoked.Body)
	}
	if denied := write(); denied.Code != 403 {
		t.Fatalf("previous signed token ignored revocation %d %s", denied.Code, denied.Body)
	}
	restored := &state{dataPath: s.dataPath}
	restored.load()
	if !reflect.DeepEqual(restored.integrationClients[before.ID].Scopes, []string{"crm.export"}) {
		t.Fatal("revocation not persisted")
	}
}
