package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func dataEventTestState(t *testing.T) *state {
	s := sysMailTestState(t)
	s.integrationClients = map[string]integrationClient{}
	s.imports = map[string]dataImportOperation{}
	s.importedEmails = map[string]bool{}
	s.saveLocked()
	return s
}
func dataEventGet(s *state, path, actor string) (int, map[string]any) {
	mux := http.NewServeMux()
	registerDATAEvents(s, mux)
	r := httptest.NewRequest("GET", path, nil)
	r.Header.Set("X-Session", actor)
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	var body map[string]any
	_ = json.Unmarshal(w.Body.Bytes(), &body)
	return w.Code, body
}
func TestDATAEventTailTypedBindingAndStableIDs(t *testing.T) {
	s := dataEventTestState(t)
	status, initial := dataEventGet(s, "/api/gateway/events", "admin")
	if status != 200 || initial["next_page_token"] == nil {
		t.Fatal(status, initial)
	}
	token := initial["next_page_token"].(string)
	s.mu.Lock()
	s.sinkReceipts = append(s.sinkReceipts, sinkReceipt{ReceiptID: "one", ReceivedAt: time.Now().UTC().Format(time.RFC3339), Outcome: "ACCEPTED"})
	s.saveLocked()
	s.mu.Unlock()
	status, got := dataEventGet(s, "/api/gateway/events?page_token="+token, "admin")
	items := got["items"].([]any)
	if status != 200 || len(items) != 1 || items[0].(map[string]any)["resource_type"] != "sink_message" {
		t.Fatal(status, got)
	}
	id := items[0].(map[string]any)["event_id"]
	_, again := dataEventGet(s, "/api/gateway/events?page_token="+token, "admin")
	if again["items"].([]any)[0].(map[string]any)["event_id"] != id {
		t.Fatal("unstable event ID")
	}
	_, empty := dataEventGet(s, "/api/gateway/events?page_token="+got["next_page_token"].(string), "admin")
	if len(empty["items"].([]any)) != 0 || empty["next_page_token"] == nil {
		t.Fatal(empty)
	}
	for _, q := range []string{"?page_size=0", "?page_size=101", "?page_size=abc", "?sort=occurred_at", "?filter=unknown:eq:x", "?filter=resource_type:gt:x", "?filter=occurred_at:gt:invalid"} {
		status, _ = dataEventGet(s, "/api/gateway/events"+q, "admin")
		if status != 422 {
			t.Fatal(q, status)
		}
	}
	status, _ = dataEventGet(s, "/api/gateway/events?page_token="+token+"&filter=resource_type:eq:account", "admin")
	if status != 400 {
		t.Fatal("query-unbound cursor", status)
	}
	status, _ = dataEventGet(s, "/api/gateway/events?page_token=invalid", "admin")
	if status != 400 {
		t.Fatal(status)
	}
	status, _ = dataEventGet(s, "/api/gateway/events", "agent")
	if status != 403 {
		t.Fatal(status)
	}
}
func TestDATAEventAllCurrentModelsNoSecretProjection(t *testing.T) {
	s := dataEventTestState(t)
	s.mu.Lock()
	s.users["new"] = user{ID: "new", Email: "new@example.test", Password: "secret-password", Active: true}
	s.attachments = map[string]attachment{"attachment": {ID: "attachment", ContentBase64: "secret-file"}}
	s.imports["op"] = dataImportOperation{OperationID: "op", Actor: "admin"}
	s.integrationClients["client"] = integrationClient{ID: "client"}
	s.values["sys.publication.CONTENT.home"] = `{"content":"secret-message"}`
	s.values["sys.integration.MAIL"] = "secret-smtp"
	s.values["sys.mail.deliveries"] = `{"deliveries":{"mail":{"delivery_id":"mail","actor_id":"admin","message":{"text_body":"secret-mail"},"delivery_state":"PENDING"}}}`
	s.recordLocked("admin", "batch", "created", nil)
	events := append([]dataDomainEvent(nil), s.domainEvents...)
	s.mu.Unlock()
	seen := map[string]bool{}
	for _, e := range events {
		seen[e.ResourceType] = true
	}
	for _, kind := range []string{"account", "attachment", "operation", "integration_client", "publication", "integration", "mail_delivery"} {
		if !seen[kind] {
			t.Fatal("missing model", kind)
		}
	}
	b, _ := json.Marshal(events)
	if strings.Contains(string(b), "secret-") {
		t.Fatal("event exposed record secrets")
	}
	before := len(events)
	s.mu.Lock()
	s.recordLocked("admin", "audit", "only-audit", nil)
	s.mu.Unlock()
	if len(s.domainEvents) != before {
		t.Fatal("audit causes recursive domain event")
	}
	s.mu.Lock()
	delete(s.users, "new")
	s.recordLocked("admin", "new", "deleted", nil)
	s.mu.Unlock()
	if s.domainEvents[len(s.domainEvents)-1].ChangeKind != "DELETED" {
		t.Fatal("deletion not logged")
	}
}
func TestDATAEventFailedCommitRollsBackModelAndLog(t *testing.T) {
	s := dataEventTestState(t)
	before := len(s.domainEvents)
	blocked := filepath.Join(t.TempDir(), "file")
	_ = os.WriteFile(blocked, []byte("file"), 0600)
	s.mu.Lock()
	s.dataPath = blocked
	s.users["failed"] = user{ID: "failed", Active: true}
	s.recordLocked("admin", "failed", "created", nil)
	s.mu.Unlock()
	if s.dbErr == nil || len(s.domainEvents) != before {
		t.Fatal("failed transaction published event", s.dbErr)
	}
	if _, exists := s.users["failed"]; exists {
		t.Fatal("failed transaction leaked record")
	}
}
func TestDATAEventRealProcessRestart(t *testing.T) {
	if root := os.Getenv("DATA_EVENT_RESTART_DIR"); root != "" {
		raw, e := os.ReadFile(filepath.Join(root, "state.json"))
		if e != nil {
			t.Fatal(e)
		}
		var p persistedState
		_ = json.Unmarshal(raw, &p)
		s := &state{dataPath: root}
		s.restore(p)
		status, got := dataEventGet(s, "/api/gateway/events?page_token="+os.Getenv("DATA_EVENT_RESTART_TOKEN"), "admin")
		if status != 200 || len(got["items"].([]any)) != 1 || got["items"].([]any)[0].(map[string]any)["resource_type"] != "sink_message" {
			t.Fatal(status, got)
		}
		return
	}
	s := dataEventTestState(t)
	_, initial := dataEventGet(s, "/api/gateway/events", "admin")
	s.mu.Lock()
	s.sinkReceipts = append(s.sinkReceipts, sinkReceipt{ReceiptID: "after-tail", Outcome: "ACCEPTED"})
	s.saveLocked()
	s.mu.Unlock()
	command := exec.Command(os.Args[0], "-test.run=^TestDATAEventRealProcessRestart$")
	command.Env = append(os.Environ(), "DATA_EVENT_RESTART_DIR="+s.dataPath, "DATA_EVENT_RESTART_TOKEN="+initial["next_page_token"].(string))
	if out, e := command.CombinedOutput(); e != nil {
		t.Fatalf("restarted reader failed: %v %s", e, out)
	}
}
func TestDATAImportStableAccountIdentityAndAdvancedInstant(t *testing.T) {
	s := dataEventTestState(t)
	mux := http.NewServeMux()
	registerDATAImports(s, mux)
	send := func(name string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", "/api/v1/admin/imports", strings.NewReader(`{"model":"resident_account","records":[{"email":"import@example.test","login_identifier":"import_user","display_name":"`+name+`","contact_category":"RESIDENT"}]}`))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("X-Session", "admin")
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		return w
	}
	if w := send("First"); w.Code != 202 {
		t.Fatal(w.Code, w.Body.String())
	}
	first := s.users["import@example.test"]
	if w := send("Changed"); w.Code != 202 {
		t.Fatal(w.Code, w.Body.String())
	}
	second := s.users["import@example.test"]
	a, e := time.Parse(time.RFC3339Nano, first.UpdatedAt)
	if e != nil {
		t.Fatal(e)
	}
	b, e := time.Parse(time.RFC3339Nano, second.UpdatedAt)
	if e != nil || !b.After(a) || second.ID != first.ID || second.CreatedAt != first.CreatedAt {
		t.Fatal(first, second)
	}
	rows := requiredExportRowsLocked(s, "accounts", a.Add(time.Nanosecond))
	found := false
	for _, row := range rows {
		if row["account_id"] == second.ID {
			found = true
			if row["updated_at"] != second.UpdatedAt {
				t.Fatal(row)
			}
		}
	}
	if !found {
		t.Fatal("changed account omitted by updated_since export")
	}
}
