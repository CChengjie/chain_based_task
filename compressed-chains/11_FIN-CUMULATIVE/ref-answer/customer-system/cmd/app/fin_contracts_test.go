package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestFINServedDocumentAndCompiledVocabularyShareGeneratedDefinitions(t *testing.T) {
	s := &state{values: map[string]string{}, users: map[string]user{}, roles: map[string]map[string]bool{}, sessions: map[string]string{}}
	mux := http.NewServeMux()
	registerDATARoots(s, mux)
	registerFND05(s, mux)
	for _, path := range []string{"/api/docs", "/api/v1/public/vocabularies?language=EN"} {
		r := httptest.NewRecorder()
		mux.ServeHTTP(r, httptest.NewRequest("GET", path, nil))
		if r.Code != 200 {
			t.Fatalf("public outcome %s status=%d", path, r.Code)
		}
		var got, expected any
		if json.Unmarshal(r.Body.Bytes(), &got) != nil {
			t.Fatal("not public JSON")
		}
		if path == "/api/docs" {
			_ = json.Unmarshal(finPublicAPIBytes, &expected)
		} else {
			raw, _ := json.Marshal(map[string]any{"language": "EN", "vocabularies": vocabularies("EN")})
			_ = json.Unmarshal(raw, &expected)
		}
		actual, _ := json.Marshal(got)
		want, _ := json.Marshal(expected)
		if string(actual) != string(want) {
			t.Fatal("served definition differs from native generated definition")
		}
	}
	r := httptest.NewRecorder()
	mux.ServeHTTP(r, httptest.NewRequest("POST", "/api/docs", nil))
	if r.Code != 405 {
		t.Fatal("generated document route accepted invalid method")
	}
}

func TestFINReceiverMethodDefinitionMatchesRealHandler(t *testing.T) {
	var document struct {
		Paths map[string]map[string]any `json:"paths"`
	}
	if json.Unmarshal(finPublicAPIBytes, &document) != nil {
		t.Fatal("invalid public document")
	}
	methods := document.Paths["/api/v1/civicworks/assign"]
	if methods["post"] == nil || methods["get"] != nil {
		t.Fatal("receiver handler method document must advertise POST and exclude GET")
	}
	client := &civicWorksClient{}
	mux := http.NewServeMux()
	mux.HandleFunc("/api/v1/civicworks/assign", client.assign)
	for _, test := range []struct {
		method string
		want   int
	}{{"GET", 405}, {"POST", 503}} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest(test.method, "/api/v1/civicworks/assign", nil))
		if w.Code != test.want {
			t.Fatalf("real receiver method outcome %s=%d", test.method, w.Code)
		}
	}
}

func TestFINGeneratedProtectedModelsRetainsActualPublicAuthBoundary(t *testing.T) {
	var document struct {
		Paths map[string]map[string]map[string]any `json:"paths"`
	}
	if json.Unmarshal(finPublicAPIBytes, &document) != nil {
		t.Fatal("invalid generated document")
	}
	op := document.Paths["/api/gateway/models"]["get"]
	if len(op["security"].([]any)) == 0 {
		t.Fatal("protected models omitted authentication requirement")
	}
	s := &state{values: map[string]string{}, users: map[string]user{}, sessions: map[string]string{}, sessionTimes: map[string]sessionLifetime{}}
	mux := http.NewServeMux()
	registerDATAModels(s, mux)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, httptest.NewRequest("GET", "/api/gateway/models", nil))
	if w.Code != 401 {
		t.Fatalf("unauthenticated protected models returned %d", w.Code)
	}
	for _, path := range []string{"/api/v1/admin/branding", "/api/v1/admin/content", "/api/v1/admin/help", "/api/v1/auth/password-reset/request", "/api/v1/staff/audit-events/export"} {
		if len(document.Paths[path]) == 0 {
			t.Fatalf("statically registered operation omitted: %s", path)
		}
	}
}
