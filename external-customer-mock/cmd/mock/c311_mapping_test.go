package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestC311MappingNormativeConsumerAndObservation(t *testing.T) {
	t.Setenv("MAP_API_TOKEN", "mapping-consumer-private")
	s := fixture(t)
	send := func(body, token string) *httptest.ResponseRecorder {
		r := httptest.NewRequest("POST", "/internal/integrations/mapping/geocode", strings.NewReader(body))
		r.Header.Set("Content-Type", "application/json")
		r.Header.Set("Authorization", "Bearer "+token)
		w := httptest.NewRecorder()
		s.c311Geocode(w, r)
		return w
	}
	if w := send(`{"address":"100 Example Street, Buffalo, NY 14201"}`, "incorrect"); w.Code != 401 {
		t.Fatal(w.Code)
	}
	for _, x := range []struct {
		input, address string
		lat, lon       float64
	}{{"  100  example STREET, Buffalo, NY 14201  ", "100 Example Street, Buffalo, NY 14201", 42.9001, -78.8801}, {"200 Example Avenue, Buffalo, NY 14202", "200 Example Avenue, Buffalo, NY 14202", 42.901, -78.881}, {"300 Sample Road, Buffalo, NY 14203", "300 Sample Road, Buffalo, NY 14203", 42.8995, -78.8775}} {
		raw, _ := json.Marshal(map[string]string{"address": x.input})
		w := send(string(raw), "mapping-consumer-private")
		var out map[string]any
		json.Unmarshal(w.Body.Bytes(), &out)
		if w.Code != 200 || out["address"] != x.address || out["latitude"] != x.lat || out["longitude"] != x.lon || out["provider"] != "BENCHMARK_MAP" || out["precision_digits"] != float64(4) {
			t.Fatal(w.Body.String())
		}
	}
	if w := send(`{"address":"unknown"}`, "mapping-consumer-private"); w.Code != 404 {
		t.Fatal(w.Code)
	}
	s.Faults["map"] = true
	if w := send(`{"address":"100 Example Street, Buffalo, NY 14201"}`, "mapping-consumer-private"); w.Code != 503 {
		t.Fatal(w.Code)
	}
	if len(s.MappingObservations) != 5 || s.MappingObservations[0].Address != "100 Example Street, Buffalo, NY 14201" || s.MappingObservations[4].Status != 503 {
		t.Fatal(s.MappingObservations)
	}
	m := http.NewServeMux()
	registerC311Mapping(s, m)
	r := httptest.NewRequest("GET", "/__fixture/v1/mapping/observations", nil)
	w := httptest.NewRecorder()
	m.ServeHTTP(w, r)
	if w.Code != 401 && w.Code != 403 {
		t.Fatal("control observation leaked", w.Code)
	}
}

func TestC311OrdersObservationIsProtectedActualState(t *testing.T) {
	s := fixture(t)
	s.Orders["observed-b"] = workOrder{ID: "observed-b", SourceCaseID: "business-b", Status: "ASSIGNED"}
	s.Orders["observed-a"] = workOrder{ID: "observed-a", SourceCaseID: "business-a", Status: "COMPLETED"}
	mux := http.NewServeMux()
	registerC311Mapping(s, mux)
	for _, row := range []struct {
		token, run string
		want       int
	}{{consumerToken, runID, 401}, {controlToken, "different-run", 403}, {controlToken, runID, 200}} {
		r := httptest.NewRequest("GET", "/__fixture/v1/c311/work-orders", nil)
		r.Header.Set("Authorization", "Bearer "+row.token)
		r.Header.Set("X-Benchmark-Run-Id", row.run)
		w := httptest.NewRecorder()
		mux.ServeHTTP(w, r)
		if w.Code != row.want {
			t.Fatalf("scope %d %s", w.Code, w.Body.String())
		}
		if row.want == 200 {
			var body struct {
				Items []workOrder `json:"items"`
			}
			json.Unmarshal(w.Body.Bytes(), &body)
			if len(body.Items) != 2 || body.Items[0].SourceCaseID != "business-a" || body.Items[1].SourceCaseID != "business-b" {
				t.Fatalf("actual ordered state %+v", body.Items)
			}
		}
	}
}
