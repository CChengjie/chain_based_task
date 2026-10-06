package main

import (
	"context"
	"database/sql"
	"database/sql/driver"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
)

type webHealthDriver struct{}
type webHealthConnection struct{}

var webHealthPingFails atomic.Bool

func (webHealthDriver) Open(string) (driver.Conn, error) { return webHealthConnection{}, nil }
func (webHealthConnection) Prepare(string) (driver.Stmt, error) {
	return nil, errors.New("not supported")
}
func (webHealthConnection) Close() error              { return nil }
func (webHealthConnection) Begin() (driver.Tx, error) { return nil, errors.New("not supported") }
func (webHealthConnection) Ping(context.Context) error {
	if webHealthPingFails.Load() {
		return errors.New("test database unavailable")
	}
	return nil
}
func init() { sql.Register("web-health-test", webHealthDriver{}) }
func TestWEBHealthUsesActualDatabaseReadiness(t *testing.T) {
	db, err := sql.Open("web-health-test", "")
	if err != nil {
		t.Fatal(err)
	}
	defer db.Close()
	s := &state{ready: true, db: db}
	m := http.NewServeMux()
	registerFND01(s, m)
	defer webHealthPingFails.Store(false)
	for _, fail := range []bool{false, true} {
		webHealthPingFails.Store(fail)
		w := httptest.NewRecorder()
		m.ServeHTTP(w, httptest.NewRequest("GET", "/healthz", nil))
		var b map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &b); err != nil {
			t.Fatal(err)
		}
		if fail {
			if w.Code != 503 || b["error"] != "TEMPORARILY_UNAVAILABLE" || b["database"] == "ok" {
				t.Fatalf("failed database reported ready: %s", w.Body.String())
			}
		} else if w.Code != 200 || b["status"] != "ok" || b["database"] != "ok" {
			t.Fatalf("actual successful database result missing: %s", w.Body.String())
		}
	}
}
