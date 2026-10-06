package main

import (
	_ "embed"
	"encoding/json"
	"fmt"
	"net/http"
	"regexp"
	"sort"
	"strings"
)

//go:embed sys-translation-catalogue.json
var sysCatalogueJSON []byte
var sysHelpContexts = map[string]string{"public_request_submission": "public.request.submit", "anonymous_status_lookup": "public.request.lookup", "staff_triage": "staff.request.triage", "reassignment": "staff.request.reassign", "bulk_update": "staff.request.bulk-update", "workflow_authoring": "admin.workflow.author", "report_creation": "staff.report.create", "branding_publication": "admin.branding.publish"}

type sysPublicationVersion struct {
	Version     int            `json:"version"`
	State       map[string]any `json:"state"`
	PublishedAt string         `json:"published_at"`
	PublishedBy string         `json:"published_by"`
}
type sysPublication struct {
	Kind      string                  `json:"kind"`
	Key       *string                 `json:"key"`
	Draft     map[string]any          `json:"draft"`
	Published map[string]any          `json:"published"`
	Version   int                     `json:"version"`
	UpdatedAt string                  `json:"updated_at"`
	History   []sysPublicationVersion `json:"-"`
}
type sysPublicationStored struct {
	Record  sysPublication          `json:"record"`
	History []sysPublicationVersion `json:"history"`
}

func sysAdminActor(s *state, w http.ResponseWriter, r *http.Request) (string, bool) {
	s.mu.Lock()
	actor := actorFrom(r, s)
	allowed := s.roles[actor]["platform_administrator"] || s.users[actor].ActorType == "platform_administrator"
	s.mu.Unlock()
	if actor == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	if !allowed {
		apiError(w, 403, "FORBIDDEN", "platform administrator required", false)
		return "", false
	}
	return actor, true
}
func sysCloneObject(value map[string]any) map[string]any {
	if value == nil {
		return nil
	}
	raw, _ := json.Marshal(value)
	var out map[string]any
	json.Unmarshal(raw, &out)
	return out
}
func sysPublicationKey(kind, key string) string { return "sys.publication." + kind + "." + key }
func sysStorePublicationLocked(s *state, p sysPublication) {
	raw, _ := json.Marshal(sysPublicationStored{Record: p, History: p.History})
	s.values[sysPublicationKey(p.Kind, func() string {
		if p.Key == nil {
			return ""
		}
		return *p.Key
	}())] = string(raw)
}
func sysGetPublicationLocked(s *state, kind, key string) (sysPublication, bool) {
	if s.values == nil {
		s.values = map[string]string{}
	}
	if raw := s.values[sysPublicationKey(kind, key)]; raw != "" {
		var stored sysPublicationStored
		if json.Unmarshal([]byte(raw), &stored) == nil {
			stored.Record.History = stored.History
			return stored.Record, true
		}
	}
	p := sysPublication{Kind: kind, Version: 1, UpdatedAt: autNow().UTC().Format("2006-01-02T15:04:05.999999999Z07:00"), History: []sysPublicationVersion{}}
	if kind == "BRANDING" {
		var directory struct {
			Branding map[string]any `json:"branding"`
		}
		json.Unmarshal(cityDirectoryJSON, &directory)
		p.Draft = sysCloneObject(directory.Branding)
	} else {
		p.Key = &key
		var catalogue struct {
			Content map[string]map[string]any `json:"content"`
			Help    map[string]map[string]any `json:"help"`
		}
		json.Unmarshal(sysCatalogueJSON, &catalogue)
		if kind == "CONTENT" {
			p.Draft = sysCloneObject(catalogue.Content[key])
		} else if kind == "HELP" {
			context, known := sysHelpContexts[key]
			if !known {
				return p, false
			}
			p.Draft = sysCloneObject(catalogue.Help[context])
			p.Published = sysCloneObject(p.Draft)
			p.History = append(p.History, sysPublicationVersion{Version: 1, State: sysCloneObject(p.Published), PublishedAt: p.UpdatedAt, PublishedBy: "system"})
		} else {
			return p, false
		}
	}
	if p.Draft == nil {
		return p, false
	}
	sysStorePublicationLocked(s, p)
	s.saveLocked()
	return p, true
}
func sysSelectedLanguage(s *state, r *http.Request) string {
	lang := strings.ToUpper(r.URL.Query().Get("language"))
	if lang == "" {
		lang = strings.ToUpper(r.URL.Query().Get("locale"))
	}
	if lang == "EN" || lang == "ES" || lang == "VI" {
		return lang
	}
	if c, err := r.Cookie("city311_language"); err == nil && (c.Value == "EN" || c.Value == "ES" || c.Value == "VI") {
		return c.Value
	}
	s.mu.Lock()
	actor := actorFrom(r, s)
	lang = s.users[actor].PreferredLanguage
	s.mu.Unlock()
	if lang == "EN" || lang == "ES" || lang == "VI" {
		return lang
	}
	return "EN"
}
func sysPublicHelp(s *state, w http.ResponseWriter, r *http.Request) bool {
	key := strings.TrimPrefix(r.URL.Path, "/api/v1/public/help/")
	if _, ok := sysHelpContexts[key]; !ok {
		return false
	}
	s.mu.Lock()
	record, ok := sysGetPublicationLocked(s, "HELP", key)
	s.mu.Unlock()
	if !ok || record.Published == nil {
		apiError(w, 404, "NOT_FOUND", "help key not found", false)
		return true
	}
	language := sysSelectedLanguage(s, r)
	contentLanguage := language
	content, _ := record.Published[language].(string)
	if content == "" {
		content, _ = record.Published["EN"].(string)
		contentLanguage = "EN"
	}
	jsonResponse(w, 200, map[string]any{"help_key": key, "context_key": sysHelpContexts[key], "language": language, "content_language": contentLanguage, "content": content, "version": record.Version, "updated_at": record.UpdatedAt})
	return true
}
func init() { registrations = append(registrations, registerSYSPublications) }
func registerSYSPublications(s *state, mux *http.ServeMux) {
	for _, family := range []struct{ path, kind string }{{"/api/v1/admin/branding", "BRANDING"}, {"/api/v1/admin/content", "CONTENT"}, {"/api/v1/admin/help", "HELP"}} {
		path, kind := family.path, family.kind
		handler := func(w http.ResponseWriter, r *http.Request) {
			actor, ok := sysAdminActor(s, w, r)
			if !ok {
				return
			}
			rest := strings.TrimPrefix(strings.TrimPrefix(r.URL.Path, path), "/")
			key, action := "", ""
			if kind == "BRANDING" {
				action = rest
			} else {
				parts := strings.Split(rest, "/")
				key = parts[0]
				if len(parts) > 1 {
					action = strings.Join(parts[1:], "/")
				}
			}
			if kind == "CONTENT" && key == "" && r.Method == "GET" {
				s.mu.Lock()
				items := []sysPublication{}
				for _, k := range []string{"HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"} {
					if p, ok := sysGetPublicationLocked(s, kind, k); ok {
						items = append(items, p)
					}
				}
				s.mu.Unlock()
				jsonResponse(w, 200, map[string]any{"items": items})
				return
			}
			s.mu.Lock()
			defer s.mu.Unlock()
			p, exists := sysGetPublicationLocked(s, kind, key)
			if !exists {
				apiError(w, 404, "NOT_FOUND", "publication key not found", false)
				return
			}
			if r.Method == "GET" && action == "" {
				if s.dbErr != nil {
					apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "publication persistence unavailable", true)
					return
				}
				jsonResponse(w, 200, p)
				return
			}
			if r.Method == "GET" && action == "versions" {
				history := append([]sysPublicationVersion{}, p.History...)
				sort.Slice(history, func(i, j int) bool { return history[i].Version > history[j].Version })
				jsonResponse(w, 200, map[string]any{"items": history})
				return
			}
			if r.Method == "POST" && action == "preview" {
				jsonResponse(w, 200, map[string]any{"kind": p.Kind, "key": p.Key, "preview_version": p.Version + 1, "state": p.Draft, "generated_at": autNow().UTC().Format("2006-01-02T15:04:05.999999999Z07:00")})
				return
			}
			if (r.Method == "PATCH" && action == "") || (r.Method == "POST" && (action == "publish" || action == "rollback")) {
				before := sysAuditSnapshot(p)
				if !sysCumulativePublicationIfMatch(w, r, p.Version) {
					return
				}
				if r.Method == "PATCH" {
					var patch map[string]any
					if json.NewDecoder(r.Body).Decode(&patch) != nil || patch == nil {
						sysValidationError(w, "", "INVALID_FORMAT")
						return
					}
					if field := sysPublicationPatchError(kind, patch); field != "" {
						sysValidationError(w, field, "INVALID_VALUE")
						return
					}
					next := sysCloneObject(p.Draft)
					for field, value := range patch {
						next[field] = value
					}
					p.Draft = next
					p.Version++
				} else {
					next := sysCloneObject(p.Draft)
					if action == "rollback" {
						if len(p.History) < 2 {
							sysValidationError(w, "", "INVALID_VALUE")
							return
						}
						next = sysCloneObject(p.History[len(p.History)-2].State)
					}
					p.Version++
					p.Published = next
					p.History = append(p.History, sysPublicationVersion{Version: p.Version, State: sysCloneObject(next), PublishedAt: autNow().UTC().Format("2006-01-02T15:04:05.999999999Z07:00"), PublishedBy: actor})
				}
				p.UpdatedAt = autNow().UTC().Format("2006-01-02T15:04:05.999999999Z07:00")
				sysStorePublicationLocked(s, p)
				s.recordLocked(actor, sysPublicationKey(kind, key), "publication."+func() string {
					if r.Method == "PATCH" {
						return "draft_updated"
					}
					return action
				}(), sysRequestAuditMetadata(w, r, map[string]string{"kind": kind, "key": key, "entity_type": strings.ToLower(kind), "before_values": before, "after_values": sysAuditSnapshot(p)}))
				if s.dbErr != nil {
					apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "publication persistence unavailable", true)
					return
				}
				jsonResponse(w, 200, p)
				return
			}
			apiError(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		}
		mux.HandleFunc(path, handler)
		mux.HandleFunc(path+"/", handler)
	}
	mux.HandleFunc("/api/v1/public/branding", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		p, ok := sysGetPublicationLocked(s, "BRANDING", "")
		s.mu.Unlock()
		if !ok || p.Published == nil {
			apiError(w, 404, "NOT_FOUND", "brand is not published", false)
			return
		}
		jsonResponse(w, 200, p.Published)
	})
	mux.HandleFunc("/api/v1/public/content/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		key := strings.TrimPrefix(r.URL.Path, "/api/v1/public/content/")
		s.mu.Lock()
		p, ok := sysGetPublicationLocked(s, "CONTENT", key)
		s.mu.Unlock()
		if !ok || p.Published == nil {
			apiError(w, 404, "NOT_FOUND", "content is not published", false)
			return
		}
		language := sysSelectedLanguage(s, r)
		contentLanguage := language
		content, _ := p.Published[language].(string)
		if content == "" {
			content, _ = p.Published["EN"].(string)
			contentLanguage = "EN"
		}
		jsonResponse(w, 200, map[string]any{"content_key": key, "language": language, "content_language": contentLanguage, "content": content, "version": p.Version, "updated_at": p.UpdatedAt})
	})
	mux.HandleFunc("/api/v1/system/vocabularies", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		jsonResponse(w, 200, map[string]any{"language": sysSelectedLanguage(s, r), "vocabularies": vocabularies(sysSelectedLanguage(s, r))})
	})
}
func sysPublicationPatchError(kind string, patch map[string]any) string {
	for key, value := range patch {
		text, ok := value.(string)
		if !ok {
			return "/" + key
		}
		if kind != "BRANDING" {
			if key != "EN" && key != "ES" && key != "VI" {
				return "/" + key
			}
			continue
		}
		switch key {
		case "organisation_name", "logo", "logo_alt", "favicon", "public_wallpaper", "login_header", "public_header", "public_footer", "primary_colour", "accent_colour", "font_family":
		default:
			return "/" + key
		}
		if text == "" {
			return "/" + key
		}
		if (key == "primary_colour" || key == "accent_colour") && !regexp.MustCompile(`^#[0-9a-fA-F]{6}$`).MatchString(text) {
			return "/" + key
		}
		if key == "font_family" && text != "System Sans" && text != "Inter" && text != "Source Sans 3" {
			return "/" + key
		}
	}
	return ""
}
func sysVocabularyValues() map[string][]string {
	return map[string][]string{"actor_role": {"service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer"}, "application_role": {"public_visitor", "constituent", "service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer", "integration_client"}, "department_code": {"PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES"}, "district_code": {"NORTH", "CENTRAL", "SOUTH"}, "contact_category": {"RESIDENT", "BUSINESS", "BUSINESS_OWNER", "VETERAN", "NEIGHBORHOOD_ASSOCIATION", "GOVERNMENT", "OTHER"}, "audit_actor_type": {"constituent", "staff", "integration_client", "system"}, "integration_kind": {"CIVICWORKS", "MAPPING", "WORKFLOW_OAUTH", "MAIL", "IDENTITY"}, "identity_provider": {"oidc", "saml"}}
}

// DATA 6.29 supersedes the inherited syntax boundary: malformed If-Match is
// a missing expected version (428), while a well-formed stale value is 409.
func sysCumulativePublicationIfMatch(w http.ResponseWriter, r *http.Request, current int) bool {
	match := r.Header.Get("If-Match")
	if !regexp.MustCompile(`^"[0-9]+"$`).MatchString(match) {
		apiError(w, 428, "EXPECTED_VERSION_REQUIRED", "quoted expected version is required", false)
		return false
	}
	// Decimal leading zeros do not alter the represented version.
	digits := strings.TrimLeft(strings.Trim(match, "\""), "0")
	if digits == "" {
		digits = "0"
	}
	if digits != fmt.Sprint(current) {
		jsonResponse(w, 409, map[string]any{"error": "VERSION_CONFLICT", "message": "stale version", "retryable": false, "current_version": current})
		return false
	}
	return true
}
