package main

import (
	"encoding/json"
	"testing"
)

func TestCMPCatalogueSeedPersistsEditsAndDeletes(t *testing.T) {
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	if len(s.modules) != 2 || len(s.namespaces) != 1 || len(s.pages) != 3 || len(s.charts) != 1 {
		t.Fatalf("incomplete seed inventory: %d %d %d %d", len(s.modules), len(s.namespaces), len(s.pages), len(s.charts))
	}
	var contact, area string
	for id, m := range s.modules {
		if m.Handle == "department_contact" {
			contact = id
		}
		if m.Handle == "service_area" {
			area = id
		}
		if len(m.Fields) != 7 || m.Version != 1 {
			t.Fatal("field inventory/version")
		}
	}
	m := s.modules[contact]
	if m.Permissions["department_manager"]["delete"] != false || m.Permissions["department_manager"]["condition"].(map[string]any)["field"] != "department_code" {
		t.Fatal("manager scope")
	}
	if s.modules[area].Fields[4]["ref_module_id"] != contact || s.modules[area].Fields[6]["max_items"] != float64(5) {
		t.Fatal("cross module reference/file bound")
	}
	if len(s.records[area]) != 0 || len(s.records[contact]) != 0 {
		t.Fatal("unexpected seeded records")
	}
	before, _ := json.Marshal(s.persisted())
	if s.provisionCMPCatalogue() {
		t.Fatal("provision twice")
	}
	after, _ := json.Marshal(s.persisted())
	if string(before) != string(after) {
		t.Fatal("repeat seed changed state")
	}
	m.Name = "Administrator retained edit"
	m.Version = 2
	s.modules[contact] = m
	s.saveLocked()
	reloaded := &state{dataPath: s.dataPath}
	reloaded.load()
	if reloaded.modules[contact].Name != "Administrator retained edit" {
		t.Fatal("restart lost edit")
	}
	delete(reloaded.modules, contact)
	reloaded.saveLocked()
	again := &state{dataPath: s.dataPath}
	again.load()
	if _, exists := again.modules[contact]; exists || len(again.modules) != 1 {
		t.Fatal("restart recreated deleted catalogue module")
	}
}
