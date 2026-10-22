package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"reflect"
	"strings"
	"testing"
	"time"
)

func TestDATALegacyQueueMetadataAndRestart(t *testing.T) {
	s := contentTestState(t)
	s.queues = []map[string]string{{"payload": "previously committed"}}
	mux := newProductMux(s)
	for _, register := range features() {
		register(s, mux)
	}
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	legacy := s.data.Records["queue/"+s.queues[0]["id"]]
	if legacy.ID == "" || legacy.Version != 1 || legacy.CreatedAt == "" || legacy.UpdatedAt != legacy.CreatedAt {
		t.Fatal("legacy queued business record lacks stable identity and metadata", legacy)
	}
	h := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	r := httptest.NewRequest("POST", "/api/v1/system/queues/enqueue", strings.NewReader(`{"payload":"new work","id":"caller-id","created_at":"1900-01-01T00:00:00Z","updated_at":"1900-01-01T00:00:00Z","version":"999"}`))
	r.Header.Set("Content-Type", "application/json")
	r.Header.Set("X-CSRF-Token", dataCSRFToken("admin-session"))
	r.AddCookie(&http.Cookie{Name: "city311_session", Value: "admin-session"})
	w := httptest.NewRecorder()
	h.ServeHTTP(w, r)
	if w.Code != 201 || len(s.queues) != 2 {
		t.Fatal("queue creation failed", w.Code, w.Body.String())
	}
	queued := s.queues[1]
	record := s.data.Records["queue/"+queued["id"]]
	if record.ID == "" || record.ID == "caller-id" || record.Version != 1 || record.CreatedAt == "" || record.CreatedAt == "1900-01-01T00:00:00Z" || record.UpdatedAt != record.CreatedAt {
		t.Fatal("queue metadata is not server maintained", record)
	}
	var created int
	for _, event := range s.data.Events {
		if event.ResourceType == "queue" && event.ResourceID == record.ID && event.ChangeKind == "CREATED" {
			created++
		}
	}
	if created != 1 {
		t.Fatal("queue commit must produce one creation event", created)
	}
	before, _ := json.Marshal(s.queues)
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	loaded := sysTestState(t)
	loaded.dataPath = s.dataPath
	loaded.load()
	after, _ := json.Marshal(loaded.queues)
	if string(before) != string(after) || !reflect.DeepEqual(record, loaded.data.Records["queue/"+record.ID]) || !reflect.DeepEqual(legacy, loaded.data.Records["queue/"+legacy.ID]) {
		t.Fatal("restart changed queue metadata or contents")
	}
}

func TestDATAPostgreSQLQueueMetadataSurvivesRestart(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	s := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal("database setup failed", s.dbErr)
	}
	s.queues = []map[string]string{{"payload": "keep original work"}}
	if err := s.persistLocked(); err != nil {
		t.Fatal(err)
	}
	first := s.data.Records["queue/"+s.queues[0]["id"]]
	if first.ID == "" || first.Version != 1 || first.CreatedAt == "" || first.UpdatedAt != first.CreatedAt {
		t.Fatal("persisted queue lacks DATA metadata", first)
	}
	restarted := &state{db: db, dataPath: t.TempDir(), stop: make(chan struct{}), ctx: ctx}
	initializeDatabase(restarted)
	if !restarted.ready.Load() || !reflect.DeepEqual(first, restarted.data.Records["queue/"+first.ID]) || len(restarted.queues) != 1 || restarted.queues[0]["payload"] != "keep original work" {
		t.Fatal("PostgreSQL restart changed committed queue")
	}
}
