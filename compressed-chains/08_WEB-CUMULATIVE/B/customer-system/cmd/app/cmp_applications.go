package main

import (
	"net/http"
	"sort"
)

func init() { registrations = append(registrations, registerCMPApplications) }
func registerCMPApplications(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/compose/applications", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) || !cmpAuthorize(s, w, r, false) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := cmpActorLocked(s, r)
		isAdmin := s.roles[actor]["platform_administrator"] || s.users[actor].ActorType == "platform_administrator" || actor == "platform-admin"
		items := []map[string]any{}
		for _, app := range []struct{ ID, Handle, Name string }{{"app_staff", "staff", "Staff workspace"}, {"app_admin", "admin", "Administration"}} {
			visible := isAdmin
			if app.ID == "app_staff" {
				for _, role := range []string{"service_agent", "supervisor", "department_manager", "workflow_designer"} {
					visible = visible || s.roles[actor][role]
				}
			}
			if !visible {
				continue
			}
			namespaces := []string{}
			for _, namespace := range s.namespaces {
				if namespace.Enabled {
					for _, id := range namespace.ApplicationIDs {
						if id == app.ID {
							namespaces = append(namespaces, namespace.ID)
							break
						}
					}
				}
			}
			sort.Strings(namespaces)
			items = append(items, map[string]any{"application_id": app.ID, "handle": app.Handle, "name": app.Name, "namespace_ids": namespaces})
		}
		jsonResponse(w, 200, map[string]any{"items": items})
	})
}
