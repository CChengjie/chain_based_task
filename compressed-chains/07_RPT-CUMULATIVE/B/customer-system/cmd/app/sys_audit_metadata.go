package main

import (
	"encoding/json"
	"net/http"
	"strings"
)

// Bind at the actual handler while the causing request's response ID is in
// scope. Never synthesize missing historical request IDs at export time.
func sysRequestAuditMetadata(w http.ResponseWriter, r *http.Request, metadata map[string]string) map[string]string {
	out := map[string]string{}
	for key, value := range metadata {
		out[key] = value
	}
	if out["correlation_id"] == "" {
		out["correlation_id"] = w.Header().Get("X-Request-Id")
	}
	out["source_channel"] = "api"
	if out["entity_type"] == "" {
		path := r.URL.Path
		switch {
		case strings.Contains(path, "/branding"):
			out["entity_type"] = "branding"
		case strings.Contains(path, "/help"):
			out["entity_type"] = "help"
		case strings.Contains(path, "/content"):
			out["entity_type"] = "content"
		case strings.Contains(path, "/integrations/"):
			out["entity_type"] = "integration"
		case strings.Contains(path, "/identity"):
			out["entity_type"] = "identity_configuration"
		case strings.Contains(path, "/attachment"):
			out["entity_type"] = "attachment"
		case strings.Contains(path, "/mail"):
			out["entity_type"] = "mail"
		case strings.Contains(path, "/session") || strings.Contains(path, "/login") || strings.Contains(path, "/logout"):
			out["entity_type"] = "session"
		case strings.Contains(path, "/account") || strings.Contains(path, "/password") || strings.Contains(path, "/user"):
			out["entity_type"] = "account"
		case strings.Contains(path, "/role"):
			out["entity_type"] = "role_assignment"
		case strings.Contains(path, "/setting"):
			out["entity_type"] = "setting"
		case strings.Contains(path, "/queue"):
			out["entity_type"] = "queue"
		case strings.Contains(path, "/reminder"):
			out["entity_type"] = "reminder"
		case strings.Contains(path, "/calendar"):
			out["entity_type"] = "calendar"
		case strings.Contains(path, "/export"):
			out["entity_type"] = "export"
		default:
			out["entity_type"] = "operation"
		}
	}
	return out
}
func sysAuditSnapshot(value any) string {
	raw, _ := json.Marshal(value)
	safe := sysExportSafeValues(string(raw))
	safe = sysAuditExcludeBodiesAndCredentials(safe).(map[string]any)
	raw, _ = json.Marshal(safe)
	return string(raw)
}

func sysAuditExcludeBodiesAndCredentials(value any) any {
	switch values := value.(type) {
	case map[string]any:
		out := map[string]any{}
		for key, item := range values {
			name := strings.ToLower(key)
			if (strings.Contains(name, "credential") && !strings.HasSuffix(name, "_configured")) || name == "text_body" || name == "html_body" || name == "contentbase64" || name == "content_base64" || name == "attachment_body" || name == "mail_body" {
				continue
			}
			out[key] = sysAuditExcludeBodiesAndCredentials(item)
		}
		return out
	case []any:
		out := make([]any, len(values))
		for i, item := range values {
			out[i] = sysAuditExcludeBodiesAndCredentials(item)
		}
		return out
	default:
		return value
	}
}
