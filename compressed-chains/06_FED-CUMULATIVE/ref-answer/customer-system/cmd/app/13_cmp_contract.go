package main

import (
	"encoding/json"
	"net/http"
	"strings"
	"time"
)

type cmpNamespace struct {
	ID             string   `json:"namespace_id"`
	Slug           string   `json:"slug"`
	Name           string   `json:"name"`
	Enabled        bool     `json:"enabled"`
	Version        int      `json:"version"`
	ApplicationIDs []string `json:"application_ids"`
	CreatedAt      string   `json:"created_at"`
	UpdatedAt      string   `json:"updated_at"`
}
type cmpModule struct {
	Permissions map[string]map[string]any `json:"permissions"`
	ID          string                    `json:"module_id"`
	NamespaceID string                    `json:"namespace_id"`
	Handle      string                    `json:"handle"`
	Name        string                    `json:"name"`
	CreatedAt   string                    `json:"created_at"`
	UpdatedAt   string                    `json:"updated_at"`
	Labels      map[string]string         `json:"labels"`
	Fields      []map[string]any          `json:"fields"`
	Version     int                       `json:"version"`
}
type cmpRecord struct {
	ID          string         `json:"record_id"`
	NamespaceID string         `json:"namespace_id"`
	ModuleID    string         `json:"module_id"`
	Values      map[string]any `json:"values"`
	Version     int            `json:"version"`
	CreatedAt   string         `json:"created_at"`
	UpdatedAt   string         `json:"updated_at"`
	CreatedBy   string         `json:"created_by"`
	UpdatedBy   string         `json:"updated_by"`
}

func init() { registrations = append(registrations, registerCMPContract) }

// Work-order 4.1-4.13, 11.1-12.13 and 18.1-18.10: durable Compose boundary resources.
func registerCMPContract(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/compose/attachments/", func(w http.ResponseWriter, r *http.Request) { handleCMPAttachment(s, w, r) })
	mux.HandleFunc("/api/compose", func(w http.ResponseWriter, r *http.Request) {
		jsonResponse(w, 200, map[string]string{"boundary": "compose"})
	})
	mux.HandleFunc("/api/compose/namespaces", func(w http.ResponseWriter, r *http.Request) {
		if !cmpAuthorize(s, w, r, r.Method != http.MethodGet) {
			return
		}
		if r.Method == http.MethodGet {
			s.mu.Lock()
			defer s.mu.Unlock()
			items := make([]cmpNamespace, 0, len(s.namespaces))
			for _, n := range s.namespaces {
				if n.Enabled {
					items = append(items, n)
				}
			}
			jsonResponse(w, 200, map[string]any{"items": items, "next_page_token": "", "total_count": len(items)})
			return
		}
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		var in struct {
			Slug           string    `json:"slug"`
			Name           string    `json:"name"`
			Enabled        *bool     `json:"enabled"`
			ApplicationIDs *[]string `json:"application_ids"`
		}
		decoder := json.NewDecoder(r.Body)
		decoder.DisallowUnknownFields()
		if decoder.Decode(&in) != nil || !validSlug(in.Slug) || strings.TrimSpace(in.Name) == "" {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid namespace", false)
			return
		}
		n := cmpNamespace{Slug: in.Slug, Name: in.Name, Enabled: true, ApplicationIDs: []string{"app_staff"}}
		if in.Enabled != nil {
			n.Enabled = *in.Enabled
		}
		if in.ApplicationIDs != nil {
			n.ApplicationIDs = append([]string{}, (*in.ApplicationIDs)...)
		}
		if !cmpNamespaceApplicationsValid(n.ApplicationIDs) {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid application identifiers", false)
			return
		}
		n.CreatedAt = time.Now().UTC().Format(time.RFC3339Nano)
		n.UpdatedAt = n.CreatedAt
		s.mu.Lock()
		defer s.mu.Unlock()
		for _, old := range s.namespaces {
			if old.Slug == n.Slug {
				apiErrorCMP(w, 409, "DUPLICATE", "namespace slug already exists", false)
				return
			}
		}
		n.ID = "ns-" + n.Slug
		n.Version = 1
		s.namespaces[n.ID] = n
		s.recordLocked(cmpActorLocked(s, r), n.ID, "namespace.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "namespace", "before_values": "{}", "after_values": sysAuditSnapshot(n)}))
		jsonResponse(w, 201, n)
	})
	mux.HandleFunc("/api/compose/namespaces/", func(w http.ResponseWriter, r *http.Request) {
		parts := strings.Split(strings.Trim(strings.TrimPrefix(r.URL.Path, "/api/compose/namespaces/"), "/"), "/")
		id := parts[0]
		if id == "" {
			apiErrorCMP(w, 404, "NOT_FOUND", "namespace not found", false)
			return
		}
		// Work-order 2.16-2.19, 4.5-4.6, 5.10, 11.8-11.15,
		// 12.7-12.8 and 14.6-14.8: classify by path segments, not a
		// substring supplied by the caller.
		staffRead := len(parts) == 2 && parts[1] == "navigation" && r.Method == http.MethodGet
		chartReport := len(parts) == 4 && parts[1] == "charts" && parts[3] == "report" && r.Method == http.MethodGet
		pageRead := len(parts) == 3 && parts[1] == "pages" && r.Method == http.MethodGet
		recordPath := len(parts) >= 4 && parts[1] == "modules" && parts[3] == "records"
		if !cmpAuthorize(s, w, r, !staffRead && !recordPath && !pageRead && !chartReport) {
			return
		}
		if recordPath {
			moduleID, recordID := cmpRecordRouteParts(parts)
			if !cmpRecordRequestPermission(s, w, r, moduleID, recordID) {
				return
			}
		}
		s.mu.Lock()
		namespace, exists := s.namespaces[id]
		s.mu.Unlock()
		if !exists || (!namespace.Enabled && len(parts) >= 2 && parts[1] == "modules") {
			apiErrorCMP(w, 404, "NOT_FOUND", "namespace not found", false)
			return
		}
		if len(parts) >= 2 && parts[1] == "navigation" {
			handleCMPNavigation(s, w, r, id)
			return
		}
		if len(parts) == 2 && ((parts[1] == "export" && r.Method == http.MethodGet) || (parts[1] == "import" && r.Method == http.MethodPost)) { handleCMPDefinition(s,w,r,id); return }
		if len(parts) >= 2 && parts[1] == "pages" {
			handleCMPPages(s, w, r, id, parts[2:])
			return
		}
		if len(parts) >= 2 && parts[1] == "charts" {
			handleCMPCharts(s, w, r, id, parts[2:])
			return
		}
		if len(parts) >= 2 && (parts[1] == "pages" || parts[1] == "charts") {
			handleCMPCollection(s, w, r, id, parts[1])
			return
		}
		if len(parts) >= 2 && parts[1] == "modules" {
			handleCMPModules(s, w, r, id, parts[2:])
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		n, ok := s.namespaces[id]
		if !ok {
			apiErrorCMP(w, 404, "NOT_FOUND", "namespace not found", false)
			return
		}
		if r.Method == http.MethodGet {
			jsonResponse(w, 200, n)
			return
		}
		if r.Method == http.MethodDelete {
			for _, module := range s.modules {
				if module.NamespaceID == id && len(s.records[module.ID]) > 0 {
					apiErrorCMP(w, 422, "VALIDATION_ERROR", "namespace contains records", false)
					return
				}
			}
			delete(s.namespaces, id)
			s.saveLocked()
			w.WriteHeader(http.StatusNoContent)
			return
		}
		if r.Method == http.MethodPatch {
			if !cmpIfMatch(w, r, n.Version) {
				return
			}
			var in struct {
				Slug           *string   `json:"slug"`
				Name           *string   `json:"name"`
				Enabled        *bool     `json:"enabled"`
				ApplicationIDs *[]string `json:"application_ids"`
			}
			decoder := json.NewDecoder(r.Body)
			decoder.DisallowUnknownFields()
			if decoder.Decode(&in) != nil {
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid namespace", false)
				return
			}
			if in.Slug != nil && !validSlug(*in.Slug) {
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid slug", false)
				return
			}
			if in.Name != nil {
				if strings.TrimSpace(*in.Name) == "" {
					apiErrorCMP(w, 422, "VALIDATION_ERROR", "name is required", false)
					return
				}
				n.Name = *in.Name
			}
			if in.Slug != nil {
				for otherID, other := range s.namespaces {
					if otherID != id && other.Slug == *in.Slug {
						apiErrorCMP(w, 409, "DUPLICATE", "namespace slug already exists", false)
						return
					}
				}
				n.Slug = *in.Slug
			}
			if in.Enabled != nil {
				n.Enabled = *in.Enabled
			}
			if in.ApplicationIDs != nil {
				if !cmpNamespaceApplicationsValid(*in.ApplicationIDs) {
					apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid application identifiers", false)
					return
				}
				n.ApplicationIDs = append([]string{}, (*in.ApplicationIDs)...)
			}
			n.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)
			n.Version++
			s.namespaces[id] = n
			s.saveLocked()
			jsonResponse(w, 200, n)
			return
		}
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
	})
	mux.HandleFunc("/api/v1/admin/custom-fields", func(w http.ResponseWriter, r *http.Request) {
		if cmpAuthorize(s, w, r, true) {
			registerCustomFieldAdmin(s, w, r)
		}
	})
	mux.HandleFunc("/api/v1/admin/contact-categories", func(w http.ResponseWriter, r *http.Request) {
		if cmpAuthorize(s, w, r, true) {
			registerContactCategory(s, w, r)
		}
	})
	mux.HandleFunc("/api/v1/admin/custom-fields/", func(w http.ResponseWriter, r *http.Request) {
		if cmpAuthorize(s, w, r, true) {
			registerCustomFieldAdmin(s, w, r)
		}
	})
	mux.HandleFunc("/api/v1/admin/contact-categories/", func(w http.ResponseWriter, r *http.Request) {
		if cmpAuthorize(s, w, r, true) {
			registerContactCategory(s, w, r)
		}
	})
	mux.HandleFunc("/api/compose/records/", func(w http.ResponseWriter, r *http.Request) {
		if !cmpAuthorize(s, w, r, false) {
			return
		}
		apiErrorCMP(w, 404, "NOT_FOUND", "record not found", false)
	})
}

// Work-order 5.1-8.11 and 10.1-10.21: module schemas, records and revisions.
func handleCMPModules(s *state, w http.ResponseWriter, r *http.Request, ns string, rest []string) {
	if len(rest) == 0 {
		if r.Method == http.MethodGet {
			s.mu.Lock()
			defer s.mu.Unlock()
			items := []cmpModule{}
			for _, m := range s.modules {
				if m.NamespaceID == ns {
					items = append(items, m)
				}
			}
			jsonResponse(w, 200, map[string]any{"items": items})
			return
		}
		if r.Method != http.MethodPost {
			apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
			return
		}
		var m cmpModule
		decoder := json.NewDecoder(r.Body)
		decoder.DisallowUnknownFields()
		if decoder.Decode(&m) != nil || !validSlug(m.Handle) || strings.TrimSpace(m.Name) == "" || !cmpUniqueFieldHandles(m.Fields) || (m.Permissions != nil && !cmpPermissionsValid(m.Permissions, m.Fields, false)) {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid module", false)
			return
		}
		if m.Permissions == nil {
			m.Permissions = cmpDefaultPermissions()
		}
		m.ID = "mod-" + ns + "-" + m.Handle
		m.NamespaceID = ns
		m.Version = 1
		m.CreatedAt = time.Now().UTC().Format(time.RFC3339Nano)
		m.UpdatedAt = m.CreatedAt
		if m.Fields == nil {
			m.Fields = []map[string]any{}
		}
		s.mu.Lock()
		for _, existing := range s.modules {
			if existing.NamespaceID == ns && existing.Handle == m.Handle {
				s.mu.Unlock()
				apiErrorCMP(w, 409, "DUPLICATE", "module handle already exists", false)
				return
			}
		}
		s.modules[m.ID] = m
		s.records[m.ID] = map[string]cmpRecord{}
		s.recordLocked(cmpActorLocked(s, r), m.ID, "module.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "module", "before_values": "{}", "after_values": sysAuditSnapshot(m)}))
		s.mu.Unlock()
		jsonResponse(w, 201, m)
		return
	}
	mid := rest[0]
	s.mu.Lock()
	m, ok := s.modules[mid]
	s.mu.Unlock()
	if !ok || m.NamespaceID != ns {
		apiErrorCMP(w, 404, "NOT_FOUND", "module not found", false)
		return
	}
	if len(rest) == 2 && rest[1] == "permissions" {
		handleCMPPermissions(s, w, r, mid)
		return
	}
	if len(rest) >= 2 && rest[1] == "records" {
        if len(rest) == 3 && rest[2] == "export" {handleCMPRecordExport(s,w,r,ns,mid);return}
		if len(rest) == 4 && rest[3] == "comments" {
			handleCMPComments(s, w, r, ns, mid, rest[2])
			return
		}
		handleCMPRecords(s, w, r, m, rest[2:])
		return
	}
	if r.Method == http.MethodGet {
		jsonResponse(w, 200, m)
		return
	}
	if r.Method == http.MethodDelete {
		s.mu.Lock()
		defer s.mu.Unlock()
		if len(s.records[mid]) > 0 {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "module contains records", false)
			return
		}
		delete(s.modules, mid)
		delete(s.records, mid)
		s.recordLocked(cmpActorLocked(s, r), mid, "module.deleted", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "module", "before_values": sysAuditSnapshot(m), "after_values": "{}"}))
		w.WriteHeader(http.StatusNoContent)
		return
	}
	if r.Method == http.MethodPatch {
		if !cmpIfMatch(w, r, m.Version) {
			return
		}
		var in struct {
			Name   *string           `json:"name"`
			Fields *[]map[string]any `json:"fields"`
			Labels map[string]string `json:"labels"`
		}
		decoder := json.NewDecoder(r.Body)
		decoder.DisallowUnknownFields()
		if decoder.Decode(&in) != nil {
			apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid module", false)
			return
		}
		s.mu.Lock()
		if current := s.modules[mid]; current.Version != m.Version {
			s.mu.Unlock()
			jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "stale version", "retryable": false, "current_version": current.Version})
			return
		}
		if in.Name != nil {
			if strings.TrimSpace(*in.Name) == "" {
				s.mu.Unlock()
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "name is required", false)
				return
			}
			m.Name = *in.Name
		}
		if in.Fields != nil {
			if !cmpUniqueFieldHandles(*in.Fields) {
				s.mu.Unlock()
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "duplicate field handle", false)
				return
			}
			if !cmpStoredFieldsCompatibleLocked(s, m, *in.Fields) {
				s.mu.Unlock()
				apiErrorCMP(w, 422, "VALIDATION_ERROR", "stored values prevent field removal or type change", false)
				return
			}
			m.Fields = *in.Fields
		}
		if in.Labels != nil {
			m.Labels = in.Labels
		}
		m.Version++
		m.UpdatedAt = time.Now().UTC().Format(time.RFC3339Nano)
		s.modules[mid] = m
		s.saveLocked()
		s.mu.Unlock()
		jsonResponse(w, 200, m)
		return
	}
	apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
}

func cmpUniqueFieldHandles(fields []map[string]any) bool {
	seen := make(map[string]bool, len(fields))
	for _, field := range fields {
		handle, ok := field["handle"].(string)
		if !ok || strings.TrimSpace(handle) == "" || seen[handle] {
			return false
		}
		seen[handle] = true
	}
	return true
}

func validSlug(v string) bool {
	if len(v) < 1 || len(v) > 64 {
		return false
	}
	for _, r := range v {
		if !(r >= 'a' && r <= 'z' || r >= '0' && r <= '9' || r == '-') {
			return false
		}
	}
	return true
}
func apiErrorCMP(w http.ResponseWriter, status int, code, msg string, retry bool) {
	jsonResponse(w, status, map[string]any{"error": code, "message": msg, "retryable": retry})
}
func handleCMPCollection(s *state, w http.ResponseWriter, r *http.Request, ns, kind string) {
	store := s.pages
	if kind == "charts" {
		store = s.charts
	}
	if r.Method == http.MethodGet {
		s.mu.Lock()
		defer s.mu.Unlock()
		out := []map[string]any{}
		for _, x := range store {
			out = append(out, x)
		}
		jsonResponse(w, 200, map[string]any{"items": out})
		return
	}
	if r.Method != http.MethodPost {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		return
	}
	var x map[string]any
	if json.NewDecoder(r.Body).Decode(&x) != nil {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid definition", false)
		return
	}
	x["namespace_id"] = ns
	x["version"] = 1
	x["created_at"] = time.Now().UTC().Format(time.RFC3339)
	id, _ := x["id"].(string)
	if id == "" {
		id = kind + "-" + ns + "-1"
	}
	s.mu.Lock()
	store[id] = x
	s.saveLocked()
	s.mu.Unlock()
	jsonResponse(w, 201, x)
}
func handleCMPComments(s *state, w http.ResponseWriter, r *http.Request, ns, moduleID, recordID string) {
	if r.Method != http.MethodGet && r.Method != http.MethodPost {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method is not allowed", false)
		return
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	m, moduleExists := s.modules[moduleID]
	record, recordExists := s.records[moduleID][recordID]
	if !moduleExists || m.NamespaceID != ns || !recordExists || record.NamespaceID != ns {
		apiErrorCMP(w, 404, "NOT_FOUND", "record not found", false)
		return
	}
	actor := cmpActorLocked(s, r)
	if actor == "" {
		apiErrorCMP(w, 401, "UNAUTHENTICATED", "sign in required", false)
		return
	}
	if !cmpPermissionAllowedLocked(s, actor, m, "read", &record) {
		apiErrorCMP(w, 403, "FORBIDDEN", "record read authority required", false)
		return
	}
	if r.Method == http.MethodGet {
		jsonResponse(w, 200, map[string]any{"items": cmpCommentsOrEmpty(s.comments[recordID])})
		return
	}
	var c map[string]any
	if json.NewDecoder(r.Body).Decode(&c) != nil {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid comment", false)
		return
	}
	body, _ := c["body"].(string)
	if len([]rune(body)) < 1 || len([]rune(body)) > 2000 {
		apiErrorCMP(w, 422, "VALIDATION_ERROR", "invalid comment body", false)
		return
	}
	c["comment_id"] = recordID + "-" + time.Now().UTC().Format("150405.000")
	c["record_id"] = recordID
	c["author_id"] = actor
	c["created_at"] = time.Now().UTC().Format(time.RFC3339)
	s.comments[recordID] = append(s.comments[recordID], c)
	s.recordLocked(actor, recordID, "comment.created", sysRequestAuditMetadata(w, r, map[string]string{"entity_type": "record_comment", "after_values": sysAuditSnapshot(map[string]any{"record_id": recordID, "comment_id": c["comment_id"], "visibility": c["visibility"]})}))
	jsonResponse(w, 201, c)
}

func cmpCommentsOrEmpty(items []map[string]any) []map[string]any {
	if items == nil {
		return []map[string]any{}
	}
	return items
}
