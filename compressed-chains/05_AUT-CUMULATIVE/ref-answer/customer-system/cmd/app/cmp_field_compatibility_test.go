package main

import "testing"

func TestCMPStoredFieldCompatibility(t *testing.T) {
	m := cmpModule{ID: "m", Fields: []map[string]any{{"handle": "value", "type": "TEXT", "active": true}}}
	s := &state{records: map[string]map[string]cmpRecord{"m": {"r": {Values: map[string]any{"value": "secret"}}}}}
	if cmpStoredFieldsCompatibleLocked(s, m, nil) {
		t.Fatal("populated field removed")
	}
	if cmpStoredFieldsCompatibleLocked(s, m, []map[string]any{{"handle": "value", "type": "BOOLEAN"}}) {
		t.Fatal("invalid type change")
	}
	if !cmpStoredFieldsCompatibleLocked(s, m, []map[string]any{{"handle": "value", "type": "TEXT", "active": false}}) {
		t.Fatal("deactivation denied")
	}
	s.records["m"]["r"] = cmpRecord{Values: map[string]any{}}
	if !cmpStoredFieldsCompatibleLocked(s, m, nil) {
		t.Fatal("empty field cannot be removed")
	}
}
func TestCMPNoRuleHasNoAdminAuthority(t *testing.T) {
	s := &state{users: map[string]user{"admin": {ActorType: "platform_administrator"}}, roles: map[string]map[string]bool{}}
	for _, rules := range []map[string]map[string]any{nil, {}, {"service_agent": {"read": true}}} {
		if cmpPermissionAllowedLocked(s, "admin", cmpModule{Permissions: rules}, "read", nil) {
			t.Fatal("admin bypassed absent rule")
		}
	}
}
