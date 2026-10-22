package main

import (
	"encoding/json"
	"net/http/httptest"
	"reflect"
	"testing"
)

func TestDATAExportResidentScopes(t *testing.T) {
	for _, tc := range []struct {
		name, actorType        string
		departments, districts []string
	}{
		{"resident_with_scopes", "constituent", []string{"STREETS"}, []string{"NORTH"}},
		{"resident_without_scopes", "constituent", nil, nil},
		{"staff_with_scopes", "staff", []string{"STREETS"}, []string{"NORTH"}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s := sysTestState(t)
			s.users = map[string]user{"scope@example.test": {
				ID: "scope-account", Email: "scope@example.test", LoginIdentifier: "scope.account",
				DisplayName: "Scope export fixture", ActorType: tc.actorType, Active: true,
				Departments: tc.departments, Districts: tc.districts, Roles: []string{"existing-role"},
				CreatedAt: "2026-01-01T00:00:00Z", PreferredLanguage: "EN",
			}}
			if tc.name == "resident_with_scopes" {
				account := s.users["scope@example.test"]
				account.LoginIdentifier = "" // A federated-only resident can retain internal identity scopes.
				s.users["scope@example.test"] = account
			}
			if err := s.persistLocked(); err != nil {
				t.Fatal(err)
			}
			typedBefore, err := json.Marshal(s.data.Records["account/scope@example.test"])
			if err != nil {
				t.Fatal(err)
			}
			before, err := json.Marshal(s.users)
			if err != nil {
				t.Fatal(err)
			}
			w := httptest.NewRecorder()
			dataExportLocked(w, httptest.NewRequest("GET", "/api/v1/export/accounts", nil), s, "city311-records-office", "accounts")
			var body struct {
				Items []map[string]json.RawMessage `json:"items"`
			}
			if w.Code != 200 || json.Unmarshal(w.Body.Bytes(), &body) != nil || len(body.Items) != 1 {
				t.Fatalf("account export incomplete: status=%d", w.Code)
			}
			for key, expected := range map[string][]string{"department_codes": tc.departments, "district_codes": tc.districts} {
				if tc.actorType == "constituent" {
					expected = []string{}
				}
				var actual []string
				if err := json.Unmarshal(body.Items[0][key], &actual); err != nil {
					t.Fatal(err)
				}
				if !reflect.DeepEqual(actual, expected) {
					t.Errorf("export %s must respect actor type; actual=%v expected=%v", key, actual, expected)
				}
			}
			typedAfter, err := json.Marshal(s.data.Records["account/scope@example.test"])
			if err != nil || string(typedBefore) != string(typedAfter) {
				t.Fatal("export changed typed account state", err)
			}
			after, err := json.Marshal(s.users)
			if err != nil || string(before) != string(after) {
				t.Fatal("export changed stored user permissions", err)
			}
		})
	}
}
