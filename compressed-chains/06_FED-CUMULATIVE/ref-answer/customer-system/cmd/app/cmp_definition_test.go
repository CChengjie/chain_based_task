package main

import (
	"encoding/json"
	"net/http/httptest"
	"os"
	"reflect"
	"strings"
	"testing"
)

func TestCMPDefinitionRoundtripOpaqueReferencesAndAtomic(t *testing.T) {
	s, _ := cmpTestState(t)
	s.namespaces["source"] = cmpNamespace{ID: "source", Enabled: true}
	s.namespaces["target"] = cmpNamespace{ID: "target", Enabled: true}
	s.namespaces["invalid"] = cmpNamespace{ID: "invalid", Enabled: true}
	rules := map[string]map[string]any{"platform_administrator": {"create": true, "read": true, "update": true, "delete": true}}
	field := map[string]any{"handle": "text", "label": "Text", "type": "TEXT", "required": false, "unique": false, "multi": false, "active": true}
	s.modules["source-module"] = cmpModule{ID: "source-module", NamespaceID: "source", Handle: "source", Name: "Source", Fields: []map[string]any{field}, Permissions: rules}
	s.modules["source-reference"] = cmpModule{ID: "source-reference", NamespaceID: "source", Handle: "ref", Name: "Reference", Fields: []map[string]any{{"handle": "ref", "label": "Reference", "type": "RECORD", "required": false, "unique": false, "multi": false, "active": true, "ref_module_id": "source-module"}}, Permissions: rules}
	s.charts["chart"] = map[string]any{"chart_id": "chart", "namespace_id": "source", "handle": "report", "name": "Report", "module_id": "source-module", "report_definition": map[string]any{"dimension": "created_at", "metric": "count", "aggregation": "COUNT"}}
	s.pages["page"] = map[string]any{"page_id": "page", "namespace_id": "source", "handle": "home", "title": "Home", "visible": true, "module_id": "source-module", "navigation_parent_id": nil, "navigation_position": float64(1), "blocks": []map[string]any{{"kind": "CHART", "title": "Chart", "config": map[string]any{"chart_id": "chart"}}}}
	source := cmpDefinitionExportLocked(s, "source")
	raw, _ := json.Marshal(source)
	call := func(ns, body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", "/", strings.NewReader(body))
		w := httptest.NewRecorder()
		handleCMPDefinition(s, w, r, ns)
		return w
	}
	if w := call("target", string(raw)); w.Code != 200 || !strings.Contains(w.Body.String(), "imported") {
		t.Fatal(w.Code, w.Body)
	}
	imported := cmpDefinitionExportLocked(s, "target")
	if !reflect.DeepEqual(cmpDefinitionCopy(source), cmpDefinitionCopy(imported)) {
		t.Fatalf("roundtrip differs\n%+v\n%+v", source, imported)
	}
	for id, m := range s.modules {
		if m.NamespaceID == "target" && (id == "source-module" || id == "source-reference" || len(id) != 32) {
			t.Fatal("identifier not newly allocated")
		}
	}
	before, _ := json.Marshal(s.persisted())
	if w := call("target", string(raw)); w.Code != 200 || !strings.Contains(w.Body.String(), "unchanged") {
		t.Fatal(w.Code, w.Body)
	}
	after, _ := json.Marshal(s.persisted())
	if string(before) != string(after) {
		t.Fatal("equivalent replay changed state")
	}
	bad := strings.Replace(string(raw), `"TEXT"`, `"NOT_A_TYPE"`, 1)
	before, _ = json.Marshal(s.persisted())
	if w := call("invalid", bad); w.Code != 422 || !strings.Contains(w.Body.String(), "/modules/") {
		t.Fatal(w.Code, w.Body)
	}
	after, _ = json.Marshal(s.persisted())
	if string(before) != string(after) {
		t.Fatal("invalid document partly imported")
	}
	changed := strings.Replace(string(raw), `"Source"`, `"Changed"`, 1)
	if w := call("target", changed); w.Code != 422 {
		t.Fatal(w.Code, w.Body)
	}
}
func TestCMPDefinitionCommitFailureRollsBack(t *testing.T) {
	s, _ := cmpTestState(t)
	s.namespaces["target"] = cmpNamespace{ID: "target", Enabled: true}
	// A regular file cannot become the state directory; force a real commit error.
	file := s.dataPath + "/blocked"
	if err := os.WriteFile(file, []byte("existing"), 0600); err != nil {
		t.Fatal(err)
	}
	s.dataPath = file
	r := httptest.NewRequest("POST", "/", strings.NewReader(`{"format":"city311-compose-namespace/1","modules":[{"handle":"test","name":"Test","fields":[],"permissions":{"platform_administrator":{"create":true,"read":true,"update":true,"delete":true}}}],"pages":[],"charts":[]}`))
	w := httptest.NewRecorder()
	before := cmpDefinitionExportLocked(s, "target")
	handleCMPDefinition(s, w, r, "target")
	after := cmpDefinitionExportLocked(s, "target")
	if w.Code != 503 || !reflect.DeepEqual(before, after) {
		t.Fatal(w.Code, w.Body, before, after)
	}
}
