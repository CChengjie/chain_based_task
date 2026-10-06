package main

import (
	"encoding/json"
	"net/http"
	"sort"
	"strings"
)

type mappingObservation struct {
	Address   string  `json:"address"`
	Status    int     `json:"status"`
	Latitude  float64 `json:"latitude,omitempty"`
	Longitude float64 `json:"longitude,omitempty"`
}

// The annex consumer contract is distinct from the earlier legacy GET adapter.
func registerC311Mapping(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/internal/integrations/mapping/geocode", s.c311Geocode)
	mux.HandleFunc("/__fixture/v1/c311/work-orders", func(w http.ResponseWriter, r *http.Request) {
		if !requireControl(w, r) || !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.Lock()
		defer s.Unlock()
		ids := []string{}
		for id := range s.Orders {
			ids = append(ids, id)
		}
		sort.Strings(ids)
		items := []workOrder{}
		for _, id := range ids {
			items = append(items, s.Orders[id])
		}
		jsonOut(w, 200, map[string]any{"items": items})
	})
	mux.HandleFunc("/__fixture/v1/mapping/observations", func(w http.ResponseWriter, r *http.Request) {
		if !requireControl(w, r) || !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.Lock()
		rows := append([]mappingObservation{}, s.MappingObservations...)
		s.Unlock()
		jsonOut(w, 200, map[string]any{"items": rows})
	})
}
func (s *state) c311Geocode(w http.ResponseWriter, r *http.Request) {
	if !requireMethod(w, r, http.MethodPost) {
		return
	}
	if r.Header.Get("Authorization") != "Bearer "+env("MAP_API_TOKEN", consumerToken) {
		errorOut(w, 401, "MAP_UNAUTHENTICATED", "mapping authentication required", false)
		return
	}
	if !requireJSON(r) {
		errorOut(w, 422, "VALIDATION_ERROR", "JSON address required", false)
		return
	}
	var body struct {
		Address string `json:"address"`
	}
	d := json.NewDecoder(http.MaxBytesReader(w, r.Body, 4096))
	d.DisallowUnknownFields()
	if d.Decode(&body) != nil || strings.TrimSpace(body.Address) == "" {
		errorOut(w, 422, "VALIDATION_ERROR", "address is required", false)
		return
	}
	normalized := strings.ToLower(strings.Join(strings.Fields(body.Address), " "))
	rows := []mappingObservation{{Address: "100 Example Street, Buffalo, NY 14201", Latitude: 42.9001, Longitude: -78.8801}, {Address: "200 Example Avenue, Buffalo, NY 14202", Latitude: 42.9010, Longitude: -78.8810}, {Address: "300 Sample Road, Buffalo, NY 14203", Latitude: 42.8995, Longitude: -78.8775}}
	s.Lock()
	outage := s.Faults["map"]
	s.Unlock()
	chosen := mappingObservation{Address: strings.Join(strings.Fields(body.Address), " "), Status: 404}
	if outage {
		chosen.Status = 503
	} else {
		for _, row := range rows {
			if strings.ToLower(row.Address) == normalized {
				chosen = row
				chosen.Status = 200
				break
			}
		}
	}
	s.Lock()
	s.MappingObservations = append(s.MappingObservations, chosen)
	saved := s.saveLocked()
	s.Unlock()
	if saved != nil {
		errorOut(w, 503, "MAP_TEMPORARILY_UNAVAILABLE", "mapping observation persistence unavailable", true)
		return
	}
	if chosen.Status == 503 {
		errorOut(w, 503, "MAP_TEMPORARILY_UNAVAILABLE", "controlled mapping outage", true)
		return
	}
	if chosen.Status == 404 {
		errorOut(w, 404, "ADDRESS_NOT_FOUND", "address is not recognized", false)
		return
	}
	jsonOut(w, 200, map[string]any{"address": chosen.Address, "latitude": chosen.Latitude, "longitude": chosen.Longitude, "precision_digits": 4, "provider": "BENCHMARK_MAP"})
}
