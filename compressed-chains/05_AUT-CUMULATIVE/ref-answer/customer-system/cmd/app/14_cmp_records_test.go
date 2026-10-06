package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func cmpTestState(t *testing.T) (*state, http.Handler) {
	t.Helper()
	s := &state{dataPath: t.TempDir(), sessions: map[string]string{"valid": "staff@example.test"}, roles: map[string]map[string]bool{}, users: map[string]user{}, values: map[string]string{}, attachments: map[string]attachment{}, namespaces: map[string]cmpNamespace{}, modules: map[string]cmpModule{}, records: map[string]map[string]cmpRecord{}, revisions: map[string][]cmpRevision{}, pages: map[string]map[string]any{}, charts: map[string]map[string]any{}, comments: map[string][]map[string]any{}, categories: map[string]map[string]any{}, cmpFields: map[string]map[string]any{}, cmpRequests: map[string]cmpRequest{}}
	s.roles["staff@example.test"] = map[string]bool{"service_agent": true}
	s.namespaces["ns-city"] = cmpNamespace{ID: "ns-city", Slug: "city", Name: "City", Enabled: true, Version: 1}
	s.modules["mod-city-requests"] = cmpModule{ID: "mod-city-requests", NamespaceID: "ns-city", Handle: "requests", Name: "Requests", Version: 1, Permissions: map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}, "service_agent": {"create": true, "read": true, "update": true, "delete": true}}, Fields: []map[string]any{{"handle": "summary", "type": "TEXT", "required": true, "active": true, "min_length": float64(5)}}}
	mux := http.NewServeMux()
	registerCMPContract(s, mux)
	return s, mux
}

func cmpCall(h http.Handler, method, path, body, session, etag string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	if session != "" {
		r.Header.Set("X-Session", session)
	}
	if etag != "" {
		r.Header.Set("If-Match", etag)
	}
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	return w
}

func TestCMPRecordLifecycleAndConcurrency(t *testing.T) {
	s, h := cmpTestState(t)
	base := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	if w := cmpCall(h, http.MethodGet, base, "", "", ""); w.Code != 401 {
		t.Fatalf("unauthenticated list: %d %s", w.Code, w.Body.String())
	}
	if w := cmpCall(h, http.MethodPost, base, `{"values":{"summary":"bad"}}`, "valid", ""); w.Code != 422 {
		t.Fatalf("short summary: %d %s", w.Code, w.Body.String())
	}
	if len(s.records["mod-city-requests"]) != 0 {
		t.Fatal("validation stored a record")
	}
	w := cmpCall(h, http.MethodPost, base, `{"values":{"summary":"Valid summary"}}`, "valid", "")
	if w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body.String())
	}
	var created cmpRecord
	if err := json.Unmarshal(w.Body.Bytes(), &created); err != nil {
		t.Fatal(err)
	}
	path := base + "/" + created.ID
	if w = cmpCall(h, http.MethodGet, path, "", "valid", ""); w.Code != 200 {
		t.Fatalf("read: %d %s", w.Code, w.Body.String())
	}
	if w = cmpCall(h, http.MethodPatch, path, `{"values":{"summary":"Changed summary"}}`, "valid", ""); w.Code != 428 {
		t.Fatalf("missing If-Match: %d", w.Code)
	}
	if w = cmpCall(h, http.MethodPatch, path, `{"values":{"summary":"Changed summary"}}`, "valid", `"0"`); w.Code != 409 {
		t.Fatalf("stale If-Match: %d", w.Code)
	}
	if s.records["mod-city-requests"][created.ID].Version != 1 || len(s.revisions[created.ID]) != 1 {
		t.Fatal("stale write mutated record")
	}
	if w = cmpCall(h, http.MethodPatch, path, `{"values":{"summary":"Changed summary"}}`, "valid", `"1"`); w.Code != 200 {
		t.Fatalf("patch: %d %s", w.Code, w.Body.String())
	}
	if w = cmpCall(h, http.MethodGet, path+"/revisions", "", "valid", ""); w.Code != 200 {
		t.Fatalf("revisions: %d %s", w.Code, w.Body.String())
	}
	if len(s.revisions[created.ID]) != 2 || s.revisions[created.ID][1].Version != 2 {
		t.Fatal("revision not appended")
	}
	if w = cmpCall(h, http.MethodDelete, path, "", "valid", `"2"`); w.Code != 204 {
		t.Fatalf("delete: %d %s", w.Code, w.Body.String())
	}
	if w = cmpCall(h, http.MethodGet, path, "", "valid", ""); w.Code != 404 {
		t.Fatalf("deleted read: %d", w.Code)
	}
}

func TestCMPNamespaceAndModuleScope(t *testing.T) {
	s, h := cmpTestState(t)
	s.namespaces["ns-other"] = cmpNamespace{ID: "ns-other", Slug: "other", Name: "Other", Enabled: true, Version: 1}
	wrong := "/api/compose/namespaces/ns-other/modules/mod-city-requests/records"
	if w := cmpCall(h, http.MethodGet, wrong, "", "valid", ""); w.Code != 404 {
		t.Fatalf("cross-namespace read: %d %s", w.Code, w.Body.String())
	}
	path := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	if w := cmpCall(h, http.MethodPost, path, `{"values":{"summary":"Valid summary"}}`, "valid", ""); w.Code != 201 {
		t.Fatalf("create: %d", w.Code)
	}
	s.namespaces["ns-city"] = cmpNamespace{ID: "ns-city", Slug: "city", Name: "City", Enabled: false, Version: 2}
	if w := cmpCall(h, http.MethodGet, path, "", "valid", ""); w.Code != 404 {
		t.Fatalf("disabled namespace: %d", w.Code)
	}
	if w := cmpCall(h, http.MethodPost, "/api/compose/namespaces", `{"slug":"new","name":"New"}`, "valid", ""); w.Code != 403 {
		t.Fatalf("staff namespace creation: %d", w.Code)
	}
}

func TestCMPNamespaceAndModuleVersionedPatch(t *testing.T) {
	s, h := cmpTestState(t)
	s.roles["staff@example.test"] = map[string]bool{"platform_administrator": true}
	ns := "/api/compose/namespaces/ns-city"
	if w := cmpCall(h, http.MethodPatch, ns, `{"name":"Renamed"}`, "valid", ""); w.Code != 428 {
		t.Fatalf("missing namespace version: %d", w.Code)
	}
	if w := cmpCall(h, http.MethodPatch, ns, `{"name":"Renamed"}`, "valid", `"0"`); w.Code != 409 {
		t.Fatalf("stale namespace version: %d", w.Code)
	}
	if w := cmpCall(h, http.MethodPatch, ns, `{"name":"Renamed"}`, "valid", `"1"`); w.Code != 200 {
		t.Fatalf("namespace patch: %d %s", w.Code, w.Body.String())
	}
	if !s.namespaces["ns-city"].Enabled || s.namespaces["ns-city"].Version != 2 {
		t.Fatal("omitted enabled changed or version did not advance")
	}
	mods := ns + "/modules"
	if w := cmpCall(h, http.MethodPost, mods, `{"handle":"requests","name":"Duplicate"}`, "valid", ""); w.Code != 409 {
		t.Fatalf("duplicate module: %d", w.Code)
	}
	if s.modules["mod-city-requests"].Name != "Requests" {
		t.Fatal("duplicate creation replaced module")
	}
	mod := mods + "/mod-city-requests"
	if w := cmpCall(h, http.MethodPatch, mod, `{"name":"Changed"}`, "valid", `"0"`); w.Code != 409 {
		t.Fatalf("stale module version: %d", w.Code)
	}
	if w := cmpCall(h, http.MethodPatch, mod, `{"name":"Changed"}`, "valid", `"1"`); w.Code != 200 {
		t.Fatalf("module patch: %d %s", w.Code, w.Body.String())
	}
	if s.modules["mod-city-requests"].Version != 2 {
		t.Fatal("module version did not advance")
	}
}

func TestCMPModuleMetadataUniqueFieldsAndDelete(t *testing.T) {
	s, h := cmpTestState(t)
	s.roles["staff@example.test"] = map[string]bool{"platform_administrator": true}
	base := "/api/compose/namespaces/ns-city/modules"
	duplicate := `{"handle":"duplicate","name":"Duplicate","fields":[{"handle":"field_0"},{"handle":"field_0"}]}`
	if w := cmpCall(h, http.MethodPost, base, duplicate, "valid", ""); w.Code != 422 {
		t.Fatalf("duplicate fields: %d %s", w.Code, w.Body.String())
	}
	if _, ok := s.modules["mod-ns-city-duplicate"]; ok {
		t.Fatal("invalid module was stored")
	}
	w := cmpCall(h, http.MethodPost, base, `{"handle":"schema","name":"Schema","fields":[{"handle":"field_0"}]}`, "valid", "")
	if w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body.String())
	}
	var created cmpModule
	if err := json.Unmarshal(w.Body.Bytes(), &created); err != nil {
		t.Fatal(err)
	}
	if created.CreatedAt == "" || created.UpdatedAt == "" || created.Version != 1 {
		t.Fatalf("missing module metadata: %+v", created)
	}
	path := base + "/" + created.ID
	if w := cmpCall(h, http.MethodPatch, path, `{"fields":[{"handle":"field_0"},{"handle":"field_0"}]}`, "valid", `"1"`); w.Code != 422 {
		t.Fatalf("duplicate patch: %d %s", w.Code, w.Body.String())
	}
	if s.modules[created.ID].Version != 1 {
		t.Fatal("invalid patch changed module")
	}
	if w := cmpCall(h, http.MethodDelete, path, "", "valid", ""); w.Code != 204 {
		t.Fatalf("delete: %d %s", w.Code, w.Body.String())
	}
	if _, ok := s.modules[created.ID]; ok {
		t.Fatal("deleted module remains stored")
	}
}
