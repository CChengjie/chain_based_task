package main

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"
	"time"
)

func dataTestState() *state {
	s := &state{}
	s.ensureState()
	s.initData()
	s.users["admin"] = user{ID: "admin-id", Email: "admin", ActorType: "staff", Active: true, Roles: []string{"platform_administrator"}, CreatedAt: nowUTC()}
	s.sessions["session"] = "admin"
	s.sessionTimes["session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	return s
}
func dataRequest(s *state, method, path, body string) *httptest.ResponseRecorder {
	r := httptest.NewRequest(method, path, strings.NewReader(body))
	r.Header.Set("Content-Type", "application/json")
	r.Header.Set("X-Session", "session")
	r.Header.Set("X-CSRF-Token", csrfToken("session"))
	w := httptest.NewRecorder()
	transactionalRequests(s, dataGateway(s, http.NotFoundHandler())).ServeHTTP(w, r)
	return w
}
func TestDataImportAtomicConvergence(t *testing.T) {
	s := dataTestState()
	s.requestActive = true
	doc := object{"model": "resident_account", "records": []any{object{"email": "import@example.com", "login_identifier": "imported", "display_name": "Imported", "contact_category": "RESIDENT"}, object{"email": "broken", "login_identifier": "bad", "display_name": "Broken", "contact_category": "RESIDENT"}}}
	op := s.acceptImport(doc, "admin")
	s.executeImport(op)
	if op["status"] != "FAILED" || len(s.users) != 1 {
		t.Fatal("partial invalid import")
	}
	b, _ := json.Marshal(op["error"])
	if !bytes.Contains(b, []byte("/records/1/email")) {
		t.Fatal(string(b))
	}
	doc["records"] = doc["records"].([]any)[:1]
	op = s.acceptImport(doc, "admin")
	s.executeImport(op)
	s.syncDataLocked()
	u := s.users["import@example.com"]
	if u.Password != "" || u.PasswordHash != "" || len(u.Roles) != 0 {
		t.Fatal("import grants credential or role")
	}
	op = s.acceptImport(doc, "admin")
	s.executeImport(op)
	s.syncDataLocked()
	if s.users[u.Email].ID != u.ID || s.users[u.Email].UpdatedAt != u.UpdatedAt {
		t.Fatal("import did not converge")
	}
	if len(s.audit) != 3 {
		t.Fatal("terminal audits", len(s.audit))
	}
}
func TestDataSinkSignatureAndReplay(t *testing.T) {
	t.Setenv("GATEWAY_SINK_SECRET", strings.Repeat("x", 32))
	s := dataTestState()
	body := `{"message_id":"one","export_entity":"accounts","generated_at":"2026-01-01T00:00:00Z","row_count":2}`
	send := func(b string, age int64, valid bool) *httptest.ResponseRecorder {
		stamp := fmt.Sprint(time.Now().Unix() + age)
		h := hmac.New(sha256.New, []byte(strings.Repeat("x", 32)))
		h.Write([]byte(stamp + "." + b))
		sig := hex.EncodeToString(h.Sum(nil))
		if !valid {
			sig = "bad"
		}
		r := httptest.NewRequest("POST", "/api/gateway/sink/records-office", strings.NewReader(b))
		r.Header.Set("X-Sink-Timestamp", stamp)
		r.Header.Set("X-Sink-Signature", sig)
		w := httptest.NewRecorder()
		transactionalRequests(s, dataGateway(s, http.NotFoundHandler())).ServeHTTP(w, r)
		return w
	}
	for _, age := range []int64{-301, 301} {
		if send(body, age, true).Code != 401 {
			t.Fatal("timestamp boundary")
		}
	}
	if send(body, 0, false).Code != 401 || len(s.data.Receipts) != 0 {
		t.Fatal("invalid signature mutated")
	}
	var wg sync.WaitGroup
	for i := 0; i < 8; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			if send(body, 0, true).Code != 202 {
				t.Error("receive")
			}
		}()
	}
	wg.Wait()
	if len(s.data.Receipts) != 1 {
		t.Fatal("duplicate effects")
	}
	if send(`{"message_id":"invalid"}`, 0, true).Code != 422 || len(s.data.Receipts) != 2 {
		t.Fatal("missing rejection receipt")
	}
	if send(`{"message_id":"invalid"}`, 0, true).Code != 422 || len(s.data.Receipts) != 2 {
		t.Fatal("rejection replay")
	}
}
func TestDataListFiltersAndEventTail(t *testing.T) {
	s := dataTestState()
	for _, path := range []string{"?page_size=0", "?page_size=101", "?page_size=abc", "?filter=active:gt:true", "?filter=unknown:eq:x", "?sort=active"} {
		w := dataRequest(s, "GET", "/api/v1/admin/integration-clients"+path, "")
		if w.Code != 422 {
			t.Fatalf("%s %d %s", path, w.Code, w.Body.String())
		}
	}
	w := dataRequest(s, "GET", "/api/v1/admin/integration-clients?filter=active:eq:false", "")
	if w.Code != 200 || !strings.Contains(w.Body.String(), `"total_count":0`) {
		t.Fatal(w.Body.String())
	}
	s.appendDomain("account", "one", "CREATED", nowUTC())
	w = dataRequest(s, "GET", "/api/gateway/events", "")
	var page object
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	token := page["next_page_token"].(string)
	w = dataRequest(s, "GET", "/api/gateway/events?page_token="+token, "")
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	if len(page["items"].([]any)) != 0 {
		t.Fatal("tail repeated")
	}
	s.appendDomain("account", "two", "CREATED", nowUTC())
	w = dataRequest(s, "GET", "/api/gateway/events?page_token="+token, "")
	_ = json.Unmarshal(w.Body.Bytes(), &page)
	if len(page["items"].([]any)) != 1 {
		t.Fatal("tail missed")
	}
}
func TestDataGatewayCSRFAndVersion(t *testing.T) {
	t.Setenv("APP_BASE_URL", "https://city.example")
	s := dataTestState()
	r := httptest.NewRequest("POST", "/api/v1/admin/imports", strings.NewReader(`{}`))
	r.Header.Set("X-Session", "session")
	w := httptest.NewRecorder()
	dataGateway(s, http.NotFoundHandler()).ServeHTTP(w, r)
	if w.Code != 401 {
		t.Fatal("csrf")
	}
	for _, v := range []string{"", "1", "abc", `W/"1"`} {
		w = httptest.NewRecorder()
		r.Header.Set("If-Match", v)
		if identityExpectedVersion(w, r, 1) || w.Code != 428 {
			t.Fatal(v)
		}
	}
	w = httptest.NewRecorder()
	r.Header.Set("If-Match", `"2"`)
	if identityExpectedVersion(w, r, 1) || w.Code != 409 {
		t.Fatal("stale")
	}
}
func TestDataExportSnapshotExcludesOwnAudit(t *testing.T) {
	s := dataTestState()
	s.requestActive = true
	for i := 0; i < 3; i++ {
		s.recordLocked("admin", fmt.Sprint(i), "account.created", nil)
	}
	r := httptest.NewRequest("GET", "/api/v1/export/audit-events?page_size=1", nil)
	seen := map[string]bool{}
	for {
		w := httptest.NewRecorder()
		s.exportPage(w, r, "audit-events", "client")
		var page object
		_ = json.Unmarshal(w.Body.Bytes(), &page)
		for _, raw := range page["items"].([]any) {
			id := raw.(map[string]any)["event_id"].(string)
			if seen[id] {
				t.Fatal("duplicate")
			}
			seen[id] = true
		}
		token, ok := page["next_page_token"].(string)
		if !ok {
			break
		}
		r = httptest.NewRequest("GET", "/api/v1/export/audit-events?page_size=1&page_token="+token, nil)
	}
	if len(seen) != 3 {
		t.Fatal("snapshot includes export audit")
	}
}
func TestDataTypedValues(t *testing.T) {
	for typ, values := range map[string][]any{"TEXT": {"ok", 3}, "INTEGER": {float64(1), 1.5}, "DECIMAL": {1.2, "nan-invalid"}, "BOOLEAN": {true, "true"}, "DATE": {"2026-01-01", "2026-02-30"}, "DATETIME": {"2026-01-01T00:00:00Z", "yesterday"}, "REFERENCE": {"id", true}} {
		if !validTyped(typ, values[0]) || validTyped(typ, values[1]) {
			t.Fatal(typ)
		}
	}
}

func TestDataImportMaximumAndDuplicateBoundaries(t *testing.T) {
	s := dataTestState()
	s.requestActive = true
	rows := make([]any, 10001)
	for i := range rows {
		rows[i] = object{"email": fmt.Sprintf("row%d@example.test", i), "login_identifier": fmt.Sprintf("resident%d", i), "display_name": "Resident", "contact_category": "RESIDENT"}
	}
	op := s.acceptImport(object{"model": "resident_account", "records": rows}, "admin")
	s.executeImport(op)
	if op["status"] != "FAILED" || len(s.users) != 1 {
		t.Fatal("oversized import accepted")
	}
	op = s.acceptImport(object{"model": "resident_account", "records": rows[:10000]}, "admin")
	s.executeImport(op)
	if op["status"] != "SUCCEEDED" || len(s.users) != 10001 {
		t.Fatal("maximum import rejected")
	}
	op = s.acceptImport(object{"model": "resident_account", "records": []any{rows[0], rows[0]}}, "admin")
	s.executeImport(op)
	b, _ := json.Marshal(op["error"])
	if op["status"] != "FAILED" || !strings.Contains(string(b), "/records/1/email") {
		t.Fatal("duplicate key")
	}
}

func TestDataOnlineCLIWriterRefresh(t *testing.T) {
	db := isolatedSYSDatabase(t)
	s := &state{db: db, stop: make(chan struct{})}
	initializeDatabase(s)
	if !s.ready {
		t.Fatal(s.dbErr)
	}
	other := &state{db: db, stop: make(chan struct{})}
	initializeDatabase(other)
	other.requestActive = true
	op := other.acceptImport(object{"model": "resident_account", "records": []any{object{"email": "cli-refresh@example.test", "login_identifier": "cli-refresh", "display_name": "CLI", "contact_category": "RESIDENT"}}}, "cli")
	other.executeImport(op)
	other.requestActive = false
	if e := other.persistLocked(); e != nil {
		t.Fatal(e)
	}
	release, e := s.databaseLease(true)
	if e != nil {
		t.Fatal(e)
	}
	release()
	if s.users["cli-refresh@example.test"].ID == "" {
		t.Fatal("stale service state after external writer")
	}
}

func TestDataMaximumImportPostgreSQL(t *testing.T) {
	db := isolatedSYSDatabase(t)
	s := &state{db: db, stop: make(chan struct{})}
	initializeDatabase(s)
	rows := make([]any, 10000)
	for i := range rows {
		rows[i] = object{"email": fmt.Sprintf("bulk%d@example.test", i), "login_identifier": fmt.Sprintf("bulk%d", i), "display_name": "Bulk resident", "contact_category": "RESIDENT"}
	}
	s.requestActive = true
	op := s.acceptImport(object{"model": "resident_account", "records": rows}, "cli")
	s.executeImport(op)
	s.requestActive = false
	if op["status"] != "SUCCEEDED" {
		t.Fatal("max import validation")
	}
	if e := s.persistLocked(); e != nil {
		t.Fatal("max import persistence", e)
	}
	var count int
	if e := db.QueryRow(`SELECT count(*) FROM data_records WHERE model_key='account'`).Scan(&count); e != nil || count != 10008 {
		t.Fatal("max import durable count", count, e)
	}
}
