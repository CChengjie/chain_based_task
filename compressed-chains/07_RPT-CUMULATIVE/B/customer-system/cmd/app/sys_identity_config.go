package main

import (
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
	"encoding/json"
	"io"
	"net"
	"net/http"
	"os"
	"strings"
	"time"
)

func sysIdentityAdmin(s *state, w http.ResponseWriter, r *http.Request) bool {
	s.mu.Lock()
	defer s.mu.Unlock()
	a := actorFrom(r, s)
	if a == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return false
	}
	if s.permitted(a, "platform_administrator") || s.users[a].ActorType == "platform_administrator" {
		return true
	}
	apiError(w, 403, "FORBIDDEN", "role required", false)
	return false
}
func sysIdentityDefault() map[string]any {
	return map[string]any{"version": 1, "oidc": map[string]any{"issuer_url": os.Getenv("OIDC_ISSUER_URL"), "client_id": envOr("OIDC_CLIENT_ID", envOr("OIDC_STAFF_CLIENT_ID", "city311-staff")), "public_client_id": envOr("OIDC_PUBLIC_CLIENT_ID", "city311-public-client"), "enabled": os.Getenv("OIDC_ISSUER_URL") != "", "client_secret_configured": os.Getenv("OIDC_CLIENT_SECRET") != ""}, "saml": map[string]any{"metadata_url": os.Getenv("SAML_METADATA_URL"), "entity_id": os.Getenv("SAML_ENTITY_ID"), "enabled": os.Getenv("SAML_METADATA_URL") != ""}, "role_mappings": map[string]any{"service_agent": "service_agent", "supervisor": "supervisor", "department_manager": "department_manager", "workflow_designer": "workflow_designer", "platform_administrator": "platform_administrator"}}
}
func sysIdentityConfigLocked(s *state) map[string]any {
	out := sysIdentityDefault()
	var stored map[string]any
	if json.Unmarshal([]byte(s.values["sys.identity.configuration"]), &stored) == nil && stored != nil {
		out = stored
	}
	return out
}
func sysIdentityVersion(config map[string]any) int {
	switch v := config["version"].(type) {
	case int:
		return v
	case float64:
		return int(v)
	}
	return 1
}
func sysIdentityPatch(config, patch map[string]any) (map[string]any, string) {
	next := sysCloneObject(config)
	for section, value := range patch {
		fields, ok := value.(map[string]any)
		if !ok || (section != "oidc" && section != "saml" && section != "role_mappings") {
			return nil, section
		}
		target, ok := next[section].(map[string]any)
		if !ok {
			return nil, section
		}
		for key, value := range fields {
			field := section + "/" + key
			if section == "role_mappings" {
				role, ok := value.(string)
				if !ok || !sysIdentityRoleName(role) || key == "" {
					return nil, field
				}
			} else if key == "enabled" {
				if _, ok := value.(bool); !ok {
					return nil, field
				}
			} else {
				allowed := (section == "oidc" && (key == "issuer_url" || key == "client_id" || key == "public_client_id")) || (section == "saml" && (key == "metadata_url" || key == "entity_id"))
				text, ok := value.(string)
				if !allowed || !ok || strings.TrimSpace(text) != text {
					return nil, field
				}
				if (key == "issuer_url" || key == "metadata_url") && text != "" {
					if _, err := validateHTTPURL(text); err != nil {
						return nil, field
					}
				}
			}
			target[key] = value
		}
	}
	next["version"] = sysIdentityVersion(config) + 1
	return next, ""
}
func sysIdentityRoleName(role string) bool {
	switch role {
	case "constituent", "service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer":
		return true
	}
	return false
}

// Resolve the stored effective settings per request, rather than caching env
// defaults when handlers are registered. Disabled providers fail closed.
func sysEffectiveIdentityClient(s *state) (*identityClient, bool) {
	s.mu.Lock()
	config := sysIdentityConfigLocked(s)
	s.mu.Unlock()
	oidc := config["oidc"].(map[string]any)
	client := newIdentityClient()
	client.issuer = strings.TrimRight(oidc["issuer_url"].(string), "/")
	client.staffID = oidc["client_id"].(string)
	client.publicID = oidc["public_client_id"].(string)
	enabled, _ := oidc["enabled"].(bool)
	return client, enabled
}

type sysIntegrationRotation struct {
	Version        int    `json:"version"`
	CredentialHash string `json:"credential_hash"`
	RotatedAt      string `json:"rotated_at"`
}

func sysIntegrationRotationLocked(s *state, id string) sysIntegrationRotation {
	var result sysIntegrationRotation
	_ = json.Unmarshal([]byte(s.values["sys.integration.rotation."+id]), &result)
	return result
}
func sysIntegrationCredentialMatchesLocked(s *state, id, credential string) bool {
	stored := sysIntegrationRotationLocked(s, id)
	sum := sha256.Sum256([]byte(credential))
	digest := hex.EncodeToString(sum[:])
	return stored.CredentialHash != "" && subtle.ConstantTimeCompare([]byte(digest), []byte(stored.CredentialHash)) == 1
}
func init() { registrations = append(registrations, registerSYSIdentityAdminReads) }
func registerSYSIdentityAdminReads(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/admin/identity", func(w http.ResponseWriter, r *http.Request) {
		if !sysIdentityAdmin(s, w, r) {
			return
		}
		if r.Method != "GET" && r.Method != "PATCH" {
			w.Header().Set("Allow", "GET, PATCH")
			apiError(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		current := sysIdentityConfigLocked(s)
		if r.Method == "GET" {
			jsonResponse(w, 200, current)
			return
		}
		if !cmpIfMatch(w, r, sysIdentityVersion(current)) {
			return
		}
		var patch map[string]any
		decoder := json.NewDecoder(io.LimitReader(r.Body, 1<<20))
		if decoder.Decode(&patch) != nil || patch == nil || decoder.Decode(new(any)) != io.EOF {
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		next, field := sysIdentityPatch(current, patch)
		if field != "" {
			sysValidationError(w, field, "INVALID_VALUE")
			return
		}
		raw, _ := json.Marshal(next)
		s.values["sys.identity.configuration"] = string(raw)
		actor := s.sessions[sessionToken(r)]
		s.recordLocked(actor, "identity", "identity.configuration.updated", sysRequestAuditMetadata(w, r, map[string]string{"before_values": sysAuditSnapshot(current), "after_values": sysAuditSnapshot(next)}))
		if s.dbErr != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "identity configuration persistence unavailable", true)
			return
		}
		jsonResponse(w, 200, next)
	})
	read := func(r *http.Request) []map[string]any {
		mailStatus := "UNAVAILABLE"
		if c, e := net.DialTimeout("tcp", os.Getenv("MAIL_SMTP_ADDR"), time.Second); e == nil {
			mailStatus = "CONNECTED"
			c.Close()
		}
		identityStatus := "UNAVAILABLE"
		client, enabled := sysEffectiveIdentityClient(s)
		if enabled {
			if _, e := client.discovery(r.Context()); e == nil {
				identityStatus = "CONNECTED"
			}
		}
		s.mu.Lock()
		config := sysIdentityConfigLocked(s)
		mailRotation := sysIntegrationRotationLocked(s, "MAIL")
		identityRotation := sysIntegrationRotationLocked(s, "IDENTITY")
		s.mu.Unlock()
		return []map[string]any{{"integration_id": "MAIL", "kind": "MAIL", "connection_status": mailStatus, "configuration": map[string]any{"smtp_addr": os.Getenv("MAIL_SMTP_ADDR"), "sender": os.Getenv("MAIL_SENDER"), "username": os.Getenv("MAIL_SMTP_USERNAME"), "password_configured": os.Getenv("MAIL_SMTP_PASSWORD") != "", "credential_configured": mailRotation.CredentialHash != "", "rotation_version": mailRotation.Version}}, {"integration_id": "IDENTITY", "kind": "IDENTITY", "connection_status": identityStatus, "configuration": map[string]any{"issuer_url": config["oidc"].(map[string]any)["issuer_url"], "client_secret_configured": os.Getenv("OIDC_CLIENT_SECRET") != "", "credential_configured": identityRotation.CredentialHash != "", "rotation_version": identityRotation.Version}}}
	}
	mux.HandleFunc("/api/v1/admin/integrations", func(w http.ResponseWriter, r *http.Request) {
		if !sysIdentityAdmin(s, w, r) || !requireMethod(w, r, "GET") {
			return
		}
		jsonResponse(w, 200, map[string]any{"items": read(r)})
	})
	mux.HandleFunc("/api/v1/admin/integrations/", func(w http.ResponseWriter, r *http.Request) {
		if !sysIdentityAdmin(s, w, r) {
			return
		}
		parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/admin/integrations/"), "/")
		id := parts[0]
		if id != "MAIL" && id != "IDENTITY" {
			apiError(w, 404, "NOT_FOUND", "integration not found", false)
			return
		}
		if len(parts) == 2 && parts[1] == "rotate" && r.Method == "POST" {
			credential, err := newSessionToken()
			if err != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "credential unavailable", true)
				return
			}
			s.mu.Lock()
			defer s.mu.Unlock()
			rotation := sysIntegrationRotationLocked(s, id)
			beforeRotation := map[string]any{"rotation_version": rotation.Version, "credential_configured": rotation.CredentialHash != ""}
			rotation.Version++
			sum := sha256.Sum256([]byte(credential))
			rotation.CredentialHash = hex.EncodeToString(sum[:])
			rotation.RotatedAt = time.Now().UTC().Format(time.RFC3339Nano)
			raw, _ := json.Marshal(rotation)
			s.values["sys.integration.rotation."+id] = string(raw)
			s.recordLocked(s.sessions[sessionToken(r)], id, "integration.credential.rotated", sysRequestAuditMetadata(w, r, map[string]string{"before_values": sysAuditSnapshot(beforeRotation), "after_values": sysAuditSnapshot(map[string]any{"rotation_version": rotation.Version, "credential_configured": true})}))
			if s.dbErr != nil {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "credential persistence unavailable", true)
				return
			}
			jsonResponse(w, 200, map[string]any{"integration_id": id, "rotation_version": rotation.Version, "credential": credential})
			return
		}
		if len(parts) != 1 {
			apiError(w, 404, "NOT_FOUND", "integration operation not found", false)
			return
		}
		if !requireMethod(w, r, "GET") {
			return
		}
		for _, item := range read(r) {
			if id == item["integration_id"] {
				jsonResponse(w, 200, item)
				return
			}
		}
	})
}
