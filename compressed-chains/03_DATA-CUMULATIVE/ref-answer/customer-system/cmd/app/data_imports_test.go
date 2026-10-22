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

func TestDATAFailedImportPreservesSubmittedRowCount(t *testing.T) {
	for _, body := range []string{`{"model":"unknown","records":[{},{}]}`, `{"model":"resident_account","records":[{},{}],"extra":true}`, `{"records":[{},{}]}`} {
		t.Run(body, func(t *testing.T) {
			s := contentTestState(t)
			mux := newProductMux(s)
			registerDATAImports(s, mux)
			h := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
			call := func(method, path, body string) *httptest.ResponseRecorder {
				r := httptest.NewRequest(method, path, strings.NewReader(body))
				r.Header.Set("Content-Type", "application/json")
				r.Header.Set("X-CSRF-Token", dataCSRFToken("admin-session"))
				r.AddCookie(&http.Cookie{Name: "city311_session", Value: "admin-session"})
				w := httptest.NewRecorder()
				h.ServeHTTP(w, r)
				return w
			}
			w := call("POST", "/api/v1/admin/imports", body)
			var accepted dataImportOperation
			if err := json.Unmarshal(w.Body.Bytes(), &accepted); err != nil || w.Code != 202 || accepted.RecordCount != 2 {
				t.Fatal("import was not accepted with its submitted count", w.Code, w.Body.String(), err)
			}
			processDATAImports(s)
			operation := s.data.Imports[accepted.OperationID]
			if operation.Status != "FAILED" || operation.RecordCount != 2 || len(s.users) != 1 {
				t.Fatal("failed operation lost submitted count or changed accounts", operation)
			}
			count := 0
			for _, event := range s.audit {
				if event.Action == "import.failed" {
					count++
					if event.After["row_count"] != "2" {
						t.Fatal("terminal audit lost submitted count", event.After)
					}
				}
			}
			w = call("GET", "/api/v1/admin/imports", "")
			var listed struct {
				Items []dataImportOperation `json:"items"`
			}
			if err := json.Unmarshal(w.Body.Bytes(), &listed); err != nil || w.Code != 200 || len(listed.Items) != 1 || listed.Items[0].RecordCount != 2 || count != 1 {
				t.Fatal("list or audit lost accepted import count", w.Code, w.Body.String(), err)
			}
			loaded := sysTestState(t)
			loaded.dataPath = s.dataPath
			loaded.load()
			if loaded.data.Imports[accepted.OperationID].RecordCount != 2 {
				t.Fatal("restart lost submitted import count")
			}
		})
	}
}

func TestDATAImportAtomicConvergentAndPersistent(t *testing.T) {
	s := sysTestState(t)
	s.ensureDATAStateLocked()
	row := `{"email":"person@example.test","login_identifier":"person","display_name":"Person","contact_category":"RESIDENT"}`
	invalid := []byte(`{"model":"resident_account","records":[` + row + `,{"email":"bad","login_identifier":"other","display_name":"Other","contact_category":"RESIDENT"}]}`)
	op, e := submitDATAImportLocked(s, "operator", invalid)
	if e != nil {
		t.Fatal(e)
	}
	processDATAImports(s)
	if len(s.users) != 0 || s.data.Imports[op.OperationID].Status != "FAILED" {
		t.Fatal("partial invalid import")
	}
	valid := []byte(`{"model":"resident_account","records":[` + row + `]}`)
	op, e = submitDATAImportLocked(s, "operator", valid)
	if e != nil {
		t.Fatal(e)
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Second)
	defer cancel()
	if _, e = waitDATAImport(ctx, s, op.OperationID); e != nil {
		t.Fatal(e)
	}
	first := s.users["person@example.test"]
	if first.ID == "" || first.Password != "" || first.PasswordHash != "" || first.ActorType != "constituent" {
		t.Fatal("import credential/type")
	}
	op, e = submitDATAImportLocked(s, "operator", valid)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = waitDATAImport(ctx, s, op.OperationID); e != nil {
		t.Fatal(e)
	}
	if !reflect.DeepEqual(first, s.users[first.Email]) {
		t.Fatal("repeat import changed converged account")
	}
	loaded := sysTestState(t)
	loaded.dataPath = s.dataPath
	loaded.load()
	if loaded.users[first.Email].ID != first.ID || loaded.data.Imports[op.OperationID].Status != "SUCCEEDED" {
		t.Fatal("durability")
	}
	terminal := 0
	for _, e := range s.audit {
		if e.Action == "import.failed" || e.Action == "import.succeeded" {
			terminal++
		}
	}
	if terminal != 3 {
		t.Fatal("terminal audits", terminal)
	}
}
func TestDATAImportFirstInvalidPositionUsesDocumentOrder(t *testing.T) {
	_, _, issue := decodeResidentImport([]byte(`{"model":"resident_account","records":[{"preferred_language":"bad","email":"bad","login_identifier":"person","display_name":"Person","contact_category":"RESIDENT"}]}`))
	if issue == nil || issue.Field != "/records/0/preferred_language" {
		t.Fatal(issue)
	}
	_, _, issue = decodeResidentImport([]byte(`{"model":"resident_account","records":[{"email":"person@example.test","email":"other@example.test"}]}`))
	if issue == nil {
		t.Fatal("duplicate JSON members accepted")
	}
}

func TestDATAImportTerminalAuditPreservesRequestID(t *testing.T) {
	s := sysTestState(t)
	s.ensureDATAStateLocked()
	s.requestID = "import-correlation"
	op, err := submitDATAImportLocked(s, "operator", []byte(`{"model":"resident_account","records":[{"email":"correlation@example.test","login_identifier":"correlation","display_name":"Correlation","contact_category":"RESIDENT"}]}`))
	if err != nil {
		t.Fatal(err)
	}
	s.requestID = ""
	processDATAImports(s)
	if s.data.Imports[op.OperationID].Status != "SUCCEEDED" {
		t.Fatal("import failed")
	}
	count := 0
	for _, event := range s.audit {
		if event.Action == "import.succeeded" {
			count++
			if event.Correlation != "import-correlation" {
				t.Fatalf("lost request ID: %#v", event)
			}
		}
	}
	if count != 1 {
		t.Fatal("terminal audit count", count)
	}
}
