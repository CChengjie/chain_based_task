package main

import (
	"encoding/json"
	"io"
	"net/http"
)

func init() { registrations = append(registrations, registerSYSProfile) }

func registerSYSProfile(s *state, mux *http.ServeMux) {
	// SYS work-order 6.10-6.13: account identity is read-only in profile edits.
	mux.HandleFunc("/api/v1/account/profile", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodGet && r.Method != http.MethodPatch {
			w.Header().Set("Allow", "GET, PATCH")
			jsonResponse(w, http.StatusMethodNotAllowed, map[string]string{"error": "METHOD_NOT_ALLOWED"})
			return
		}
		s.mu.Lock()
		actor := actorFrom(r, s)
		if actor == "" {
			s.mu.Unlock()
			jsonResponse(w, http.StatusUnauthorized, map[string]string{"error": "UNAUTHENTICATED"})
			return
		}
		if r.Method == http.MethodGet {
			profile := profileProjection(s.users[actor])
			s.mu.Unlock()
			jsonResponse(w, http.StatusOK, profile)
			return
		}
		var fields map[string]json.RawMessage
		decoder := json.NewDecoder(io.LimitReader(r.Body, 1<<20))
		if decoder.Decode(&fields) != nil || fields == nil || decoder.Decode(new(any)) != io.EOF {
			s.mu.Unlock()
			sysValidationError(w, "body", "INVALID_FORMAT")
			return
		}
		account := s.users[actor]
		before := sysAuditSnapshot(profileProjection(account))
		for key, raw := range fields {
			switch key {
			case "display_name", "preferred_language", "contact_category":
				var value string
				if json.Unmarshal(raw, &value) != nil || (key == "display_name" && value == "") ||
					(key == "preferred_language" && value != "EN" && value != "ES" && value != "VI") ||
					(key == "contact_category" && (account.ActorType != "constituent" || !cmpContactCategoryAssignableLocked(s, value))) {
					s.mu.Unlock()
					sysValidationError(w, key, "INVALID_VALUE")
					return
				}
				if key == "display_name" {
					account.DisplayName = value
				} else if key == "preferred_language" {
					account.PreferredLanguage = value
				} else {
					account.ContactCategory = value
				}
			case "email_opt_out":
				if account.ActorType != "constituent" || json.Unmarshal(raw, &account.EmailOptOut) != nil {
					s.mu.Unlock()
					sysValidationError(w, key, "INVALID_VALUE")
					return
				}
			case "login_identifier":
				s.mu.Unlock()
				sysValidationError(w, key, "READ_ONLY")
				return
			default:
				s.mu.Unlock()
				sysValidationError(w, key, "INVALID_VALUE")
				return
			}
		}
		s.users[actor] = account
		s.recordLocked(actor, actor, "account.profile.updated", sysRequestAuditMetadata(w, r, map[string]string{"before_values": before, "after_values": sysAuditSnapshot(profileProjection(account))}))
		profile := profileProjection(account)
		s.mu.Unlock()
		jsonResponse(w, http.StatusOK, profile)
	})
}

func validContactCategory(value string) bool {
	switch value {
	case "RESIDENT", "BUSINESS", "BUSINESS_OWNER", "VETERAN", "NEIGHBORHOOD_ASSOCIATION", "GOVERNMENT", "OTHER":
		return true
	default:
		return false
	}
}

func profileProjection(account user) map[string]any {
	profile := map[string]any{
		"display_name": account.DisplayName, "email": account.Email, "verified_email": account.Email,
		"preferred_language": account.PreferredLanguage, "actor_type": account.ActorType,
		"login_identifier": account.LoginIdentifier,
	}
	if account.ActorType == "constituent" {
		profile["contact_category"] = account.ContactCategory
		profile["email_opt_out"] = account.EmailOptOut
	}
	return profile
}
