package main

import "testing"

func TestAUTModuleAuthorityIsRecheckedForEventActionAndHistory(t *testing.T) {
	s := autRuntimeTestState(t)
	actor := "designer@test"
	s.namespaces["scope-ns"] = cmpNamespace{ID: "scope-ns", Slug: "scope", Enabled: true}
	module := cmpModule{ID: "scope-mod", NamespaceID: "scope-ns", Handle: "source", Fields: []map[string]any{{"handle": "text", "type": "TEXT", "active": true}}, Permissions: map[string]map[string]any{"workflow_designer": {"read": true, "create": false, "update": false, "delete": false}}}
	s.modules[module.ID] = module
	workflow := autWorkflow{ID: "owned-workflow", Handle: "scope-workflow", CreatedBy: actor, RunAs: actor, Version: 1, Trigger: autTrigger{ID: "scope-trigger", EventType: "record.created", Namespace: "scope", Module: "source", Enabled: true}, Actions: []map[string]any{{"kind": "CREATE_RECORD", "namespace": "scope", "module": "source", "values": map[string]any{"text": `"denied-effect"`}}}}
	autTestActivate(s, workflow)
	record := cmpRecord{ID: "source-record", ModuleID: module.ID, NamespaceID: "scope-ns", Values: map[string]any{"text": "source"}, CreatedBy: "triggering-admin"}
	s.records[module.ID] = map[string]cmpRecord{record.ID: record}
	autQueueDomainEventLocked(s, module, record, "CREATED", "triggering-admin")
	autProcessDomainEvents(s)
	if len(s.executions) != 1 || len(s.records[module.ID]) != 1 || s.executions[0].Result == nil || *s.executions[0].Result != "FAILED" || s.executions[0].Actions[0].Reason == nil || *s.executions[0].Actions[0].Reason != "FORBIDDEN" {
		t.Fatalf("wider actor authority used: %+v", s.executions)
	}
	if !autExecutionVisibleLocked(s, actor, s.executions[0]) {
		t.Fatal("legitimate own readable history hidden")
	}
	module.Permissions["workflow_designer"]["read"] = false
	s.modules[module.ID] = module
	if autExecutionVisibleLocked(s, actor, s.executions[0]) {
		t.Fatal("revoked read authority retained in history")
	}
	autQueueDomainEventLocked(s, module, record, "CREATED", "triggering-admin")
	autProcessDomainEvents(s)
	if len(s.executions) != 1 {
		t.Fatal("unreadable snapshot created another execution")
	}
}

func TestAUTDeletionScopeUsesPreDeletionCreatorSnapshot(t *testing.T) {
	s := autRuntimeTestState(t)
	s.namespaces["ns"] = cmpNamespace{Slug: "scope"}
	module := cmpModule{ID: "module", NamespaceID: "ns", Handle: "source", Permissions: map[string]map[string]any{"workflow_designer": {"read": true, "create": false, "update": false, "delete": false, "condition": map[string]any{"kind": "creator"}}}}
	s.modules[module.ID] = module
	own := autDomainEvent{Namespace: "scope", Module: "source", ResourceID: "deleted", Values: map[string]any{}, CreatedBy: "designer@test"}
	foreign := own
	foreign.CreatedBy = "triggering-admin"
	if !autReadScopeLocked(s, "designer@test", own) || autReadScopeLocked(s, "designer@test", foreign) {
		t.Fatal("creator scope not applied to deleted record snapshot")
	}
}
