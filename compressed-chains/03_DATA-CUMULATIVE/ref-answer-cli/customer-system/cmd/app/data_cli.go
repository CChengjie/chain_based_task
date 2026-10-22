package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"net/http/httptest"
	"os"
	"time"
)

// CLI is a local operator boundary: possession of the database configuration is
// its authority. It uses the same import validator and export snapshot engine.
func runDataCLI(s *state) {
	fail := func() {
		fmt.Fprintln(os.Stderr, `{"error":"OPERATION_FAILED","message":"command did not complete","retryable":false}`)
		os.Exit(1)
	}
	if len(os.Args) != 3 || (os.Args[1] != "import" && os.Args[1] != "export") {
		fail()
	}
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	defer s.db.Close()
	release, err := s.databaseLease(false)
	if err != nil {
		fail()
	}
	defer release()
	if migrateSYS(ctx, s) != nil {
		fail()
	}
	s.initData()
	s.requestActive = true
	s.currentActor = "cli"
	if os.Args[1] == "import" {
		b, e := os.ReadFile(os.Args[2])
		if e != nil {
			fail()
		}
		r := httptest.NewRequest("POST", "/api/v1/admin/imports", bytes.NewReader(b))
		r.Header.Set("Content-Type", "application/json")
		doc, ok := readJSON(r)
		if !ok {
			fail()
		}
		op := s.acceptImport(doc, "cli")
		s.executeImport(op)
		s.requestActive = false
		if s.persistLocked() != nil {
			fail()
		}
		if op["status"] != "SUCCEEDED" {
			_ = json.NewEncoder(os.Stderr).Encode(operationPublic(op))
			os.Exit(1)
		}
		_ = json.NewEncoder(os.Stdout).Encode(operationPublic(op))
		return
	}
	token := ""
	for {
		path := "/api/v1/export/" + os.Args[2]
		if token != "" {
			path += "?page_token=" + token
		}
		r := httptest.NewRequest("GET", path, nil)
		w := httptest.NewRecorder()
		s.exportPage(w, r, os.Args[2], "cli")
		if w.Code != 200 {
			fail()
		}
		s.requestActive = false
		if s.persistLocked() != nil {
			fail()
		}
		_, _ = os.Stdout.Write(w.Body.Bytes())
		var page object
		_ = json.Unmarshal(w.Body.Bytes(), &page)
		next, ok := page["next_page_token"].(string)
		if !ok {
			return
		}
		token = next
		s.requestActive = true
	}
}
