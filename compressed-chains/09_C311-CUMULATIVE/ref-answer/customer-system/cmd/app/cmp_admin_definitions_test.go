package main

import (
	"encoding/json"
	"net/http"
	"testing"
)

func TestCMPCustomDefinitionLifecycle(t *testing.T) {
	s, h := cmpTestState(t)
	s.roles["staff@example.test"] = map[string]bool{"platform_administrator": true}
	collection := "/api/v1/admin/custom-fields"
	labels := `"labels":{"EN":"Coverage","ES":"Cobertura","VI":"Phu song"}`
	create := `{"field_key":"extra","module_id":"mod-city-requests","type":"TEXT",` + labels + `}`
	if w := cmpCall(h, http.MethodPost, collection, create, "", ""); w.Code != 401 {
		t.Fatalf("anonymous: %d", w.Code)
	}
	w := cmpCall(h, http.MethodPost, collection, create, "valid", "")
	if w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body.String())
	}
	var definition map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &definition)
	for _, key := range []string{"field_key", "module_id", "labels", "label", "type", "required", "default", "active", "options", "min_length", "max_length", "min", "max", "version", "created_at", "updated_at"} {
		if _, ok := definition[key]; !ok {
			t.Fatalf("missing %s: %s", key, w.Body.String())
		}
	}
	projected := s.modules["mod-city-requests"].Fields
	if len(projected) != 2 || projected[1]["handle"] != "extra" || projected[1]["custom_field_key"] != "extra" {
		t.Fatal(projected)
	}
	base := "/api/compose/namespaces/ns-city/modules/mod-city-requests/records"
	w = cmpCall(h, http.MethodPost, base, `{"values":{"summary":"Valid summary","extra":"historical"}}`, "valid", "")
	if w.Code != 201 {
		t.Fatalf("projected record: %d %s", w.Code, w.Body.String())
	}
	var record cmpRecord
	_ = json.Unmarshal(w.Body.Bytes(), &record)
	if w = cmpCall(h, http.MethodPatch, collection+"/extra", `{"active":false}`, "valid", `"1"`); w.Code != 200 {
		t.Fatalf("deactivate: %d %s", w.Code, w.Body.String())
	}
	if s.records[record.ModuleID][record.ID].Values["extra"] != "historical" || s.modules[record.ModuleID].Fields[1]["active"] != false {
		t.Fatal("deactivation discarded historical values")
	}
	before := len(s.audit)
	if w = cmpCall(h, http.MethodPatch, collection+"/extra", `{"type":"INTEGER"}`, "valid", `"2"`); w.Code != 422 || len(s.audit) != before || s.cmpFields["extra"]["type"] != "TEXT" {
		t.Fatalf("type mutation accepted: %d %s", w.Code, w.Body.String())
	}
	if w = cmpCall(h, http.MethodPatch, collection+"/extra", `{"active":true}`, "valid", `"1"`); w.Code != 409 {
		t.Fatalf("stale definition: %d", w.Code)
	}
	s.roles["staff@example.test"] = map[string]bool{}
	if w = cmpCall(h, http.MethodGet, collection, "", "valid", ""); w.Code != 403 {
		t.Fatalf("ordinary staff admin access: %d", w.Code)
	}
}

func TestCMPContactCategoryAssignmentLifecycle(t *testing.T) {
	s, h := cmpTestState(t)
	s.roles["staff@example.test"] = map[string]bool{"platform_administrator": true}
	w := cmpCall(h, http.MethodGet, "/api/v1/admin/contact-categories", "", "valid", "")
	if w.Code != 200 {
		t.Fatal(w.Code)
	}
	var listing struct {
		Items []map[string]any `json:"items"`
	}
	_ = json.Unmarshal(w.Body.Bytes(), &listing)
	if len(listing.Items) != 7 || listing.Items[0]["code"] != "RESIDENT" || listing.Items[6]["code"] != "OTHER" {
		t.Fatal(listing)
	}
	body := `{"code":"custom","labels":{"EN":"Custom","ES":"Personalizada","VI":"Tuy chinh"}}`
	w = cmpCall(h, http.MethodPost, "/api/v1/admin/contact-categories", body, "valid", "")
	if w.Code != 201 {
		t.Fatalf("create: %d %s", w.Code, w.Body.String())
	}
	row := importedResident{Email: "resident@example.test", LoginIdentifier: "resident", ContactCategory: "custom"}
	if issue := validateImportedResidents(s, []importedResident{row}); issue != nil {
		t.Fatal(issue)
	}
	s.users[row.Email] = user{Email: row.Email, ContactCategory: "custom", ActorType: "constituent", Active: true}
	before := len(s.audit)
	w = cmpCall(h, http.MethodPatch, "/api/v1/admin/contact-categories/custom", `{"active":false}`, "valid", "")
	if w.Code != 200 {
		t.Fatalf("deactivate: %d %s", w.Code, w.Body.String())
	}
	if s.users[row.Email].ContactCategory != "custom" || len(s.audit) != before+1 {
		t.Fatal("deactivation lost category or audit")
	}
	row.Email = "second@example.test"
	row.LoginIdentifier = "second"
	if issue := validateImportedResidents(s, []importedResident{row}); issue == nil || issue.Code != "INACTIVE_VALUE" {
		t.Fatal("inactive category assignable", issue)
	}
}
