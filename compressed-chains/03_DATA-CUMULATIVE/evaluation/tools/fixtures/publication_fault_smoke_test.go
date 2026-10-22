package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"strconv"
	"strings"
	"testing"
	"time"
)

// This file is copied only into temporary calibration smoke products. It is
// neither an application endpoint nor part of a submitted reference tree.
func TestPublicationCalibrationFault(t *testing.T) {
	t.Setenv("APP_BASE_URL", "http://city.test")
	s := sysTestState(t)
	for _, actor := range []struct{ key, role string }{{"admin", "platform_administrator"}, {"staff", "service_agent"}} {
		s.users[actor.key] = user{ID: actor.key, Email: actor.key + "@example.test", LoginIdentifier: actor.key,
			ActorType: "staff", Active: true, Roles: []string{actor.role}, CreatedAt: "2020-01-01T00:00:00Z"}
		s.sessions[actor.key] = actor.key
		s.sessionTimes[actor.key] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := newProductMux(s)
	for _, register := range features() { register(s, mux) }
	registerSYSUnknownAPI(mux)
	if err := s.persistLocked(); err != nil { t.Fatal(err) }
	handler := transactionalRequests(s, dataGateway(s, productRoutes(s, mux)))
	call := func(method, path, body, actor, version string) (int, map[string]any) {
		r := httptest.NewRequest(method, path, strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Origin", "http://city.test")
		r.Header.Set("X-CSRF-Token", dataCSRFToken(actor))
		r.Header.Set("If-Match", version)
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: actor})
		w := httptest.NewRecorder(); handler.ServeHTTP(w, r)
		var result map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &result); err != nil { t.Fatal(w.Code, w.Body.String(), err) }
		return w.Code, result
	}
	path := "/api/v1/admin/content/TERMS"
	read := func() map[string]any {
		status, record := call("GET", path, "", "admin", "")
		if status != 200 { t.Fatal("setup read", status, record) }
		return record
	}
	version := func(record map[string]any) string { return strconv.Quote(strconv.Itoa(int(record["version"].(float64)))) }
	variant := os.Getenv("PUBLICATION_CALIBRATION_VARIANT")
	before := read()
	body := `{"draft":{"EN":"Calibration changed text"}}`
	switch variant {
	case "positive":
		status, _ := call("PATCH", path, body, "staff", version(before))
		if status != 403 || read()["draft"].(map[string]any)["EN"] == "Calibration changed text" { t.Fatal("normal authority changed") }
		status, _ = call("PATCH", path, body, "admin", "")
		if status != 428 { t.Fatal("normal concurrency changed", status) }
	case "publication-allows-nonadmin":
		status, result := call("POST", path+"/preview", "", "staff", "")
		if status != 200 { t.Fatal("fault shadowed by another authorization layer", status, result) }
	case "denied-patch-applies-body", "conflict-patch-applies-body":
		actor, header, expected := "staff", version(before), 403
		if variant == "conflict-patch-applies-body" { actor, header, expected = "admin", "", 428 }
		status, result := call("PATCH", path, body, actor, header)
		if status != expected || read()["draft"].(map[string]any)["EN"] != "Calibration changed text" { t.Fatal("fault was rolled back or not reached", status, result) }
	case "accepts-stale-version", "accepts-missing-version", "accepts-malformed-version":
		header := ""
		if variant == "accepts-stale-version" { header = `"0"` }
		if variant == "accepts-malformed-version" { header = "1" }
		status, result := call("PATCH", path, body, "admin", header)
		if status != 200 || read()["draft"].(map[string]any)["EN"] != "Calibration changed text" { t.Fatal("fault shadowed by another version gate", status, result) }
	case "invalid-record-version":
		if before["version"] != float64(0) { t.Fatal("invalid version was overwritten", before) }
	default:
		status, result := call("PATCH", path, body, "admin", version(before))
		if status != 200 { t.Fatal("setup patch", status, result) }
		if variant == "stale-updated-time" {
			if read()["updated_at"] != "2000-01-01T00:00:00Z" { t.Fatal("stale time was overwritten") }; return
		}
		if variant == "unchanged-updated-time" {
			if read()["updated_at"] != before["updated_at"] { t.Fatal("unchanged time was overwritten") }; return
		}
		before = read()
		if strings.HasPrefix(variant, "rollback-") {
			for i := 0; i < 2; i++ {
				status, result = call("POST", path+"/publish", "", "admin", version(read()))
				if status != 200 { t.Fatal("setup publish", status, result) }
			}
			before = read()
		}
		action := "publish"
		if strings.HasPrefix(variant, "rollback-") { action = "rollback" }
		status, result = call("POST", path+"/"+action, "", "admin", version(before))
		if status != 200 { t.Fatal("target action", status, result) }
		field := "updated_at"
		if strings.HasSuffix(variant, "keeps-version") { field = "version" }
		if read()[field] != before[field] { t.Fatal("fault was overwritten by DAL projection", field, before, read()) }
	}
}
