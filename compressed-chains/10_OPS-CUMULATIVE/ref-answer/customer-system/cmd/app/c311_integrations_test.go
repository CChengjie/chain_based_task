package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func TestC311RealMappingConsumerAndFailurePartitions(t *testing.T) {
	calls := 0
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		if r.Method != "POST" || r.URL.Path != "/internal/integrations/mapping/geocode" || r.Header.Get("Authorization") != "Bearer private-map-token" {
			t.Errorf("consumer request %s %s", r.Method, r.URL.Path)
		}
		var b map[string]string
		json.NewDecoder(r.Body).Decode(&b)
		switch b["address"] {
		case "unknown":
			jsonResponse(w, 404, map[string]any{"error": "ADDRESS_NOT_FOUND"})
		case "outage":
			jsonResponse(w, 503, map[string]any{"error": "MAP_TEMPORARILY_UNAVAILABLE", "secret": "private-map-token"})
		default:
			jsonResponse(w, 200, map[string]any{"address": "100 Example Street, Buffalo, NY 14201", "latitude": 42.9001, "longitude": -78.8801, "precision_digits": 4, "provider": "BENCHMARK_MAP", "secret": "private-map-token"})
		}
	}))
	defer provider.Close()
	t.Setenv("MAP_BASE_URL", provider.URL)
	t.Setenv("MAP_API_TOKEN", "private-map-token")
	mux := http.NewServeMux()
	registerC311Integrations(&state{}, mux)
	for _, row := range []struct {
		address string
		status  int
		code    string
	}{{"100 Example Street", 200, ""}, {"unknown", 404, "ADDRESS_NOT_FOUND"}, {"outage", 503, "MAP_TEMPORARILY_UNAVAILABLE"}} {
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, httptest.NewRequest("POST", "/api/v1/geocode", strings.NewReader(`{"address":"`+row.address+`"}`)))
		if w.Code != row.status || strings.Contains(w.Body.String(), "private-map-token") || row.code != "" && !strings.Contains(w.Body.String(), row.code) {
			t.Fatalf("partition %s %d %s", row.address, w.Code, w.Body.String())
		}
	}
	if calls != 3 {
		t.Fatalf("actual calls %d", calls)
	}
}
func c311IntegrationState(t *testing.T) (*state, cmpRecord) {
	t.Helper()
	s := &state{dataPath: t.TempDir()}
	s.ensureState()
	mid := c311ModuleIDLocked(s)
	rec := cmpRecord{ID: "c311-integration-request", ModuleID: mid, NamespaceID: s.modules[mid].NamespaceID, Version: 1, Values: map[string]any{"status": "TRIAGED", "request_number": "SR-2026-00012", "service_type": "POTHOLE", "summary": "Road surface damage", "department_code": "STREETS", "requester_email": "private@example.test", "internal_note": "private-note", "location": `{"address":"100 Example Street, Buffalo, NY 14201","latitude":42.9001,"longitude":-78.8801}`, "history": "[]"}}
	s.records[mid][rec.ID] = rec
	return s, rec
}
func TestC311AssignmentRealPayloadAndReplay(t *testing.T) {
	s, rec := c311IntegrationState(t)
	calls := 0
	provider := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		calls++
		var b map[string]any
		json.NewDecoder(r.Body).Decode(&b)
		if b["source_case_id"] != rec.ID || b["requester_email"] != nil || b["internal_note"] != nil || r.Header.Get("Idempotency-Key") != "city311-assignment:"+rec.ID || r.Header.Get("Authorization") != "Bearer private-cw" {
			t.Errorf("unsafe or unstable payload %v", b)
		}
		jsonResponse(w, 201, map[string]any{"work_order_id": "cw-real", "source_case_id": rec.ID, "external_status_url": "http://provider.example/orders/cw-real", "version": 1, "status": "ASSIGNED"})
	}))
	defer provider.Close()
	t.Setenv("CIVICWORKS_BASE_URL", provider.URL)
	t.Setenv("CIVICWORKS_API_TOKEN", "private-cw")
	t.Setenv("BENCHMARK_RUN_ID", "owned-run")
	t.Setenv("CIVICWORKS_CALLBACK_BASE_URL", "http://app:8080")
	w := httptest.NewRecorder()
	c311AssignExternal(s, w, httptest.NewRequest("POST", "/assign", nil), rec)
	if w.Code != 200 {
		t.Fatalf("assign %d %s", w.Code, w.Body.String())
	}
	saved, _ := c311RequestLocked(s, rec.ID)
	if saved.Values["status"] != "ASSIGNED" || saved.Values["external_work_order_id"] != "cw-real" || saved.Version != 2 {
		t.Fatalf("durable %+v", saved)
	}
	w = httptest.NewRecorder()
	c311AssignExternal(s, w, httptest.NewRequest("POST", "/assign", nil), saved)
	if w.Code != 200 || calls != 1 {
		t.Fatalf("replay %d calls %d", w.Code, calls)
	}
}
func TestC311CanonicalCallbackRejectsMutationAndReplays(t *testing.T) {
	s, rec := c311IntegrationState(t)
	rec.Values["status"] = "ASSIGNED"
	rec.Values["external_work_order_id"] = "cw-real"
	rec.Values["external_status"] = "ASSIGNED"
	rec.Values["external_version"] = 1
	s.records[rec.ModuleID][rec.ID] = rec
	t.Setenv("CIVICWORKS_WEBHOOK_SECRET", "private-hook")
	event := map[string]any{"event_id": "cw-event-2", "event_type": "work_order.status_changed", "work_order_id": "cw-real", "source_case_id": rec.ID, "previous_status": "ASSIGNED", "status": "COMPLETED", "version": 2, "occurred_at": "2026-10-05T01:02:03Z"}
	send := func(e map[string]any, valid bool) int {
		raw, _ := json.Marshal(e)
		mac := hmac.New(sha256.New, []byte("private-hook"))
		mac.Write(raw)
		sig := hex.EncodeToString(mac.Sum(nil))
		if !valid {
			sig = strings.Repeat("0", 64)
		}
		r := httptest.NewRequest("POST", "/integrations/civicworks/events", strings.NewReader(string(raw)))
		r.Header.Set("X-CivicWorks-Signature", "sha256="+sig)
		r.Header.Set("X-CivicWorks-Event-Id", e["event_id"].(string))
		w := httptest.NewRecorder()
		if !c311HandleCanonicalCallback(s, w, r, raw) {
			t.Fatal("canonical hook not selected")
		}
		return w.Code
	}
	snapshot := func() string {
		r, _ := c311RequestLocked(s, rec.ID)
		raw, _ := json.Marshal(map[string]any{"record": r, "audit": s.audit})
		return string(raw)
	}
	before := snapshot()
	if code := send(event, false); code != 401 || snapshot() != before {
		t.Fatalf("bad signature mutation %d", code)
	}
	if code := send(event, true); code != 200 {
		t.Fatalf("accept %d", code)
	}
	saved, _ := c311RequestLocked(s, rec.ID)
	var history []map[string]string
	json.Unmarshal([]byte(saved.Values["history"].(string)), &history)
	if saved.Values["status"] != "RESOLVED" || len(history) != 2 || history[0]["action"] != "IN_PROGRESS" || history[1]["action"] != "RESOLVED" {
		t.Fatalf("completion history %+v", saved)
	}
	accepted := snapshot()
	if send(event, true) != 200 || snapshot() != accepted {
		t.Fatal("replay changes record/audit")
	}
	stale := sysCloneObject(event)
	stale["event_id"] = "stale"
	stale["version"] = 1
	if send(stale, true) != 409 || snapshot() != accepted {
		t.Fatal("stale changes state")
	}
	wrong := sysCloneObject(event)
	wrong["event_id"] = "wrong-order"
	wrong["version"] = 3
	wrong["previous_status"] = "ASSIGNED"
	wrong["status"] = "IN_PROGRESS"
	if send(wrong, true) != 409 || snapshot() != accepted {
		t.Fatal("newer out-of-order changes state")
	}
	changed := sysCloneObject(event)
	changed["status"] = "IN_PROGRESS"
	if send(changed, true) != 409 || snapshot() != accepted {
		t.Fatal("id body conflict changes state")
	}
}

func TestC311ReviewedReadHeadersRetainStaffAuthority(t *testing.T) {
	issuer := newIntegrationTestIssuer(t)
	token := signIntegrationTestJWT(t, issuer.Key, map[string]any{"iss": issuer.Issuer, "aud": "city-311-crm", "azp": "city311-records-office", "scope": "service_requests.write crm.export", "exp": time.Now().Add(time.Hour).Unix()})
	s, _ := c311IntegrationState(t)
	s.users["fixture-admin"] = user{ID: "fixture-admin", Active: true, ActorType: "platform_administrator"}
	s.roles["fixture-admin"] = map[string]bool{"platform_administrator": true}
	s.sessions["fixture-session"] = "fixture-admin"
	s.sessionTimes["fixture-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	s.workflows["fixture-workflow"] = autWorkflow{ID: "fixture-workflow", Handle: "real-fixture", Name: "Real definition", RunAs: "fixture-admin", CreatedBy: "fixture-admin", Trigger: autTrigger{EventType: "record.created"}}
	mux := http.NewServeMux()
	registerAUT(s, mux)
	for _, row := range []struct {
		session, bearer string
		want            int
	}{{"", token, 401}, {"incorrect", token, 401}, {"fixture-session", "", 200}} {
		r := httptest.NewRequest("GET", "/api/v1/admin/workflows/fixture-workflow", nil)
		if row.session != "" {
			r.Header.Set("X-Session", row.session)
		}
		if row.bearer != "" {
			r.Header.Set("Authorization", "Bearer "+row.bearer)
		}
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != row.want {
			t.Fatalf("staff read header authority expected %d got %d %s", row.want, w.Code, w.Body.String())
		}
	}
}
