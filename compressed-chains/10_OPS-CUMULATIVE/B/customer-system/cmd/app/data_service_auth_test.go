package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestDATAServiceRequestRequiresEffectiveWriteScope(t *testing.T) {
	provider := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", provider.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	s := sysTestState(t)
	s.ensureState()
	s.ensureIntegrationClient()
	client := s.integrationClients["city311-records-office"]
	client.Scopes = []string{"crm.export", "service_requests.write"}
	s.integrationClients[client.ID] = client
	mux := http.NewServeMux()
	registerDATA(s, mux)
	claims := map[string]any{"iss": provider.Issuer, "aud": "city-311-crm", "azp": client.ID, "scope": "service_requests.write", "exp": time.Now().Add(time.Hour).Unix()}
	valid := signIntegrationTestJWT(t, provider.Key, claims)
	post := func(token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodPost, "/api/v1/service-requests", strings.NewReader(`{"requester":{"name":"Resident"},"service_type":"road","summary":"Pothole"}`))
		r.Header.Set("Idempotency-Key", "write-1")
		if token != "" {
			r.Header.Set("Authorization", "Bearer "+token)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	for _, tc := range []struct {
		name, token, code string
		status            int
	}{
		{"absent", "", "UNAUTHENTICATED", http.StatusUnauthorized},
		{"forged", "arbitrary", "INVALID_TOKEN", http.StatusUnauthorized},
	} {
		w := post(tc.token)
		if w.Code != tc.status || !strings.Contains(w.Body.String(), tc.code) || len(s.serviceRequests) != 0 {
			t.Fatalf("%s: status=%d body=%s records=%d", tc.name, w.Code, w.Body.String(), len(s.serviceRequests))
		}
	}
	claims["scope"] = "crm.export"
	wrongScope := signIntegrationTestJWT(t, provider.Key, claims)
	if w := post(wrongScope); w.Code != http.StatusForbidden || !strings.Contains(w.Body.String(), "INSUFFICIENT_SCOPE") || len(s.serviceRequests) != 0 {
		t.Fatalf("missing scope: %d %s records=%d", w.Code, w.Body.String(), len(s.serviceRequests))
	}
	if w := post(valid); w.Code != http.StatusCreated || len(s.serviceRequests) != 1 {
		t.Fatalf("valid write: %d %s records=%d", w.Code, w.Body.String(), len(s.serviceRequests))
	}
	s.mu.Lock()
	client.Active = false
	s.integrationClients[client.ID] = client
	s.mu.Unlock()
	if w := post(valid); w.Code != http.StatusUnauthorized || !strings.Contains(w.Body.String(), "INVALID_CLIENT") || len(s.serviceRequests) != 1 {
		t.Fatalf("revoked client: %d %s records=%d", w.Code, w.Body.String(), len(s.serviceRequests))
	}
}
