package main

import (
	"net/http"
	"strings"
)

func (s *state) lookupIntegrationClient(id string) (bool, []string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.ensureDATAStateLocked()
	v, ok := s.data.Clients[id]
	return ok && v.Active, append([]string{}, v.Scopes...)
}
func registerDATAClients(s *state, mux routeRegistrar) {
	mux.HandleFunc("/api/v1/admin/integration-clients", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := dataAdminLocked(w, r, s)
		if !ok {
			return
		}
		s.ensureDATAStateLocked()
		rows := []map[string]any{}
		for key, v := range s.data.Clients {
			row := dataObject(v)
			row["id"] = s.data.Records["integration_client/"+key].ID
			rows = append(rows, row)
		}
		serveDATAListLocked(w, r, s, "clients", actor, rows)
	})
	mux.HandleFunc("/api/v1/admin/integration-clients/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := dataAdminLocked(w, r, s)
		if !ok {
			return
		}
		s.ensureDATAStateLocked()
		parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/admin/integration-clients/"), "/")
		if len(parts) != 2 || (parts[1] != "revoke" && parts[1] != "reinstate") {
			apiError(w, 404, "NOT_FOUND", "client operation not found", false)
			return
		}
		v, ok := s.data.Clients[parts[0]]
		if !ok {
			apiError(w, 404, "NOT_FOUND", "client not found", false)
			return
		}
		if !dataExpectedVersion(w, r, v.Version) {
			return
		}
		active := parts[1] == "reinstate"
		if v.Active != active {
			v.Active = active
			v.Version++
			s.data.Clients[v.ID] = v
		}
		s.recordLocked(actor, v.ID, "integration_client."+parts[1], nil)
		jsonResponse(w, 200, v)
	})
}
func init() { registrations = append(registrations, registerDATAClients) }
