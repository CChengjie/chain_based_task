package main

import (
	"encoding/json"
	"net/http"
	"reflect"
	"testing"
	"time"
)

func TestCMPNamespaceApplicationsAndInstants(t *testing.T) {
	s, h := cmpTestState(t)
	s.roles["staff@example.test"] = map[string]bool{"platform_administrator": true}
	w := cmpCall(h, http.MethodPost, "/api/compose/namespaces", `{"slug":"fresh","name":"Fresh"}`, "valid", "")
	if w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body.String())
	}
	var namespace cmpNamespace
	_ = json.Unmarshal(w.Body.Bytes(), &namespace)
	if !reflect.DeepEqual(namespace.ApplicationIDs, []string{"app_staff"}) || !namespace.Enabled || namespace.CreatedAt == "" || namespace.UpdatedAt != namespace.CreatedAt {
		t.Fatal(namespace)
	}
	if _, err := time.Parse(time.RFC3339, namespace.CreatedAt); err != nil {
		t.Fatal(err)
	}
	w = cmpCall(h, http.MethodPatch, "/api/compose/namespaces/"+namespace.ID, `{"application_ids":["app_admin"]}`, "valid", `"1"`)
	if w.Code != 200 {
		t.Fatalf("update: %d %s", w.Code, w.Body.String())
	}
	_ = json.Unmarshal(w.Body.Bytes(), &namespace)
	if !reflect.DeepEqual(namespace.ApplicationIDs, []string{"app_admin"}) || namespace.Version != 2 || namespace.CreatedAt == "" {
		t.Fatal(namespace)
	}
	before := s.namespaces[namespace.ID]
	w = cmpCall(h, http.MethodPatch, "/api/compose/namespaces/"+namespace.ID, `{"application_ids":["not-delivered"]}`, "valid", `"2"`)
	if w.Code != 422 || !reflect.DeepEqual(s.namespaces[namespace.ID], before) {
		t.Fatal("invalid association changed namespace", w.Code)
	}
	w = cmpCall(h, http.MethodPost, "/api/compose/namespaces", `{"slug":"disabled","name":"Disabled","enabled":false,"application_ids":[]}`, "valid", "")
	if w.Code != 201 {
		t.Fatal(w.Body.String())
	}
	_ = json.Unmarshal(w.Body.Bytes(), &namespace)
	if namespace.Enabled || len(namespace.ApplicationIDs) != 0 {
		t.Fatal(namespace)
	}
}
