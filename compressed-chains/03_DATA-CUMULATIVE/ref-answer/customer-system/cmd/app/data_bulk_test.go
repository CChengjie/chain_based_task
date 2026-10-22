package main

import (
	"context"
	"encoding/json"
	"fmt"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

func TestDATAPostgreSQLMaximumImportRemainsReadable(t *testing.T) {
	db := isolatedSYSDatabase(t)
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
	defer cancel()
	s := &state{db: db, ctx: ctx, stop: make(chan struct{}), dataPath: t.TempDir()}
	initializeDatabase(s)
	if !s.ready.Load() {
		t.Fatal(s.dbErr)
	}
	records := make([]map[string]any, 10000)
	for i := range records {
		records[i] = map[string]any{"email": fmt.Sprintf("bulk%05d@resident.example", i), "login_identifier": fmt.Sprintf("bulk%05d", i), "display_name": fmt.Sprintf("Resident %d", i), "contact_category": "RESIDENT"}
	}
	body, _ := json.Marshal(map[string]any{"model": "resident_account", "records": records})
	op, err := submitDATAImportLocked(s, "operator", body)
	if err != nil {
		t.Fatal(err)
	}
	processDATAImports(s)
	if s.data.Imports[op.OperationID].Status != "SUCCEEDED" {
		t.Fatalf("maximum import: %#v, err=%v", s.data.Imports[op.OperationID], s.transactionError)
	}
	handler := transactionalRequests(s, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		dataExportLocked(w, r, s, "local-operator", "accounts")
	}))
	token := ""
	for i := 0; i < 3; i++ {
		response := httptest.NewRecorder()
		handler.ServeHTTP(response, httptest.NewRequest("GET", "/api/v1/export/accounts?page_size=100&page_token="+token, nil))
		if response.Code != 200 {
			t.Fatalf("page %d after 10,000 import: %d %s err=%v", i, response.Code, response.Body.String(), s.dbErr)
		}
		var page struct {
			Items []map[string]any `json:"items"`
			Next  string           `json:"next_page_token"`
		}
		if err := json.Unmarshal(response.Body.Bytes(), &page); err != nil || len(page.Items) != 100 || page.Next == "" {
			t.Fatalf("incomplete page: %v %d", err, len(page.Items))
		}
		token = page.Next
	}
}
