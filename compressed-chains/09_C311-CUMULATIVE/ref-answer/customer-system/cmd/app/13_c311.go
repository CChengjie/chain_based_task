package main

import (
	"encoding/json"
	"net/http"
	"sync"
)

type serviceRequest struct{ ID, Number, Status, SourceChannel, OriginClass string }

var c311Mu sync.Mutex
var c311Requests = map[string]serviceRequest{}
var c311Idempotency = map[string]string{}

func init() { registrations = append(registrations, registerC311) }

func registerC311(_ *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/service-requests", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost {
			requireMethod(w, r, http.MethodPost)
			return
		}
		if r.Header.Get("Authorization") == "" {
			jsonResponse(w, 401, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		key := r.Header.Get("Idempotency-Key")
		c311Mu.Lock()
		if key != "" {
			if id := c311Idempotency[key]; id != "" {
				out := c311Requests[id]
				c311Mu.Unlock()
				jsonResponse(w, 200, out)
				return
			}
		}
		var in struct{ SourceChannel, OriginClass string }
		if json.NewDecoder(r.Body).Decode(&in) != nil {
			c311Mu.Unlock()
			jsonResponse(w, 422, map[string]string{"error": "VALIDATION_ERROR"})
			return
		}
		id := "SR-000001"
		out := serviceRequest{ID: id, Number: id, Status: "NEW", SourceChannel: in.SourceChannel, OriginClass: in.OriginClass}
		if out.SourceChannel == "" {
			out.SourceChannel = "WEB"
		}
		if out.OriginClass == "" {
			out.OriginClass = "EXTERNAL"
		}
		c311Requests[id] = out
		if key != "" {
			c311Idempotency[key] = id
		}
		c311Mu.Unlock()
		jsonResponse(w, 201, out)
	})
	mux.HandleFunc("/api/v1/service-requests/", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet {
			requireMethod(w, r, http.MethodGet)
			return
		}
		id := r.URL.Path[len("/api/v1/service-requests/"):]
		c311Mu.Lock()
		out, ok := c311Requests[id]
		c311Mu.Unlock()
		if !ok {
			jsonResponse(w, 404, map[string]string{"error": "NOT_FOUND"})
			return
		}
		jsonResponse(w, 200, out)
	})
}
