package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strconv"
	"testing"
	"time"
)

func TestDATAExportRatePrecedesFilterValidationAndPersists(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	t.Setenv("OIDC_ISSUER_URL", issuer.Issuer)
	t.Setenv("OAUTH_AUDIENCE", "city-311-crm")
	t.Setenv("EXPORT_PAGE_SIZE_DEFAULT", "2")
	token := func(client string) string {
		return signIntegrationTestJWT(t, issuer.Key, map[string]any{
			"iss": issuer.Issuer, "aud": "city-311-crm", "azp": client,
			"scope": "crm.export", "exp": time.Now().Add(time.Hour).Unix(),
		})
	}
	primaryToken, otherToken := token("city311-records-office"), token("other-rate-client")
	makeHandler := func(s *state) http.Handler {
		mux := newProductMux(s)
		registerDATAExports(s, mux)
		return transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	}
	call := func(handler http.Handler, query, bearer string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/export/accounts"+query, nil)
		r.Header.Set("Authorization", "Bearer "+bearer)
		w := httptest.NewRecorder()
		handler.ServeHTTP(w, r)
		return w
	}
	assertLimited := func(t *testing.T, w *httptest.ResponseRecorder) {
		t.Helper()
		var body struct{ Error string }
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != 429 || body.Error != "RATE_LIMITED" {
			t.Fatalf("exhausted authenticated client: status=%d body=%s", w.Code, w.Body.String())
		}
		retry, err := strconv.Atoi(w.Header().Get("Retry-After"))
		if err != nil || retry < 1 || retry > 60 {
			t.Fatalf("Retry-After must be positive whole seconds within the one-minute window: %q", w.Header().Get("Retry-After"))
		}
	}
	invalid := []string{"?page_size=0", "?page_size=1&page_size=2", "?updated_since=invalid"}
	for _, storage := range []string{"file", "postgresql"} {
		for _, rejected := range []bool{false, true} {
			name := "successful_requests"
			if rejected {
				name = "validation_errors"
			}
			t.Run(storage+"/"+name, func(t *testing.T) {
				s := sysTestState(t)
				if storage == "postgresql" {
					s.db = isolatedSYSDatabase(t)
					ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
					defer cancel()
					s.ctx = ctx
					if err := migrateSYS(ctx, s); err != nil {
						t.Fatal(err)
					}
					s.ready.Store(true)
				}
				s.ensureDATAStateLocked()
				s.data.Clients["other-rate-client"] = integrationClient{ID: "other-rate-client", Active: true, Scopes: []string{"crm.export"}, RegisteredAt: time.Now().UTC().Format(time.RFC3339Nano), Version: 1}
				if err := s.persistLocked(); err != nil {
					t.Fatal(err)
				}
				handler := makeHandler(s)
				started := time.Now()
				for i := 0; i < 60; i++ {
					query, expected := "", http.StatusOK
					if rejected {
						query, expected = invalid[i%len(invalid)], http.StatusUnprocessableEntity
					}
					if w := call(handler, query, primaryToken); w.Code != expected {
						t.Fatalf("request %d before published limit: status=%d body=%s", i+1, w.Code, w.Body.String())
					}
				}
				if time.Since(started) >= 55*time.Second {
					t.Fatal("test requests did not finish within a safe real rate window")
				}
				for _, query := range append([]string{""}, invalid...) {
					assertLimited(t, call(handler, query, primaryToken))
				}
				// The real transaction wrapper must commit rate accounting even when
				// the export returned 422. Reload its persisted state in a new handler.
				reloaded := sysTestState(t)
				reloaded.dataPath = s.dataPath
				if s.db != nil {
					reloaded.db, reloaded.ctx = s.db, s.ctx
					if err := migrateSYS(s.ctx, reloaded); err != nil {
						t.Fatal(err)
					}
					reloaded.ready.Store(true)
				} else {
					reloaded.load()
				}
				handler = makeHandler(reloaded)
				assertLimited(t, call(handler, "?page_size=0", primaryToken))
				if w := call(handler, "", otherToken); w.Code != http.StatusOK {
					t.Fatalf("different integration client inherited another client's limit: status=%d body=%s", w.Code, w.Body.String())
				}
			})
		}
	}
}
