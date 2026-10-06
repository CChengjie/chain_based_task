package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"sort"
	"strings"
)

type rptDeletion struct {
	TombstoneID string   `json:"tombstone_id"`
	RecordIDs   []string `json:"record_ids"`
	AuditIDs    []string `json:"audit_ids"`
	Status      string   `json:"deletion_status"`
}

func init() { registrations = append(registrations, registerRPTPrivacy) }
func rptVerifiedEmail(s *state, actor string) bool {
	u := s.users[actor]
	if !u.Active || u.Email == "" {
		return false
	}
	for key, value := range s.values {
		if strings.HasPrefix(key, "sys.federated_identity.") && value == actor {
			return true
		}
	}
	return false
}
func rptPrivacyAccount(s *state, id string) (string, bool) {
	for actor, u := range s.users {
		if u.ID == id || sysAccountAuditEntity(s, actor) == id {
			return actor, true
		}
	}
	return "", false
}
func rptDeletionRead(s *state, key string) (rptDeletion, bool) {
	var d rptDeletion
	v, ok := s.values["rpt.deleted."+key]
	if !ok || json.Unmarshal([]byte(v), &d) != nil {
		return d, false
	}
	return d, true
}
func registerRPTPrivacy(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/reports/contact-emails", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		a := actorFrom(r, s)
		if a == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !rptAdmin(s, a) && !s.permitted(a, "department_manager") {
			apiError(w, 403, "FORBIDDEN", "manager authority required", false)
			return
		}
		rows := []map[string]any{}
		for actor, u := range s.users {
			if !rptVerifiedEmail(s, actor) || u.EmailOptOut || !rptVisibleUser(s, a, actor, u) {
				continue
			}
			rows = append(rows, map[string]any{"id": sysAccountAuditEntity(s, actor), "email": u.Email, "display_name": u.DisplayName, "primary_category": u.ContactCategory, "preferred_language": u.PreferredLanguage, "email_opt_out": false})
		}
		sort.Slice(rows, func(i, j int) bool { return fmt.Sprint(rows[i]["id"]) < fmt.Sprint(rows[j]["id"]) })
		rptAudit(s, a, "contact-emails", rows)
		rptCSV(w, []string{"email", "display_name", "primary_category", "preferred_language", "email_opt_out"}, rows)
	})
	mux.HandleFunc("/api/v1/staff/privacy/accounts/", func(w http.ResponseWriter, r *http.Request) {
		s.mu.Lock()
		defer s.mu.Unlock()
		a := actorFrom(r, s)
		if a == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		parts := strings.Split(strings.TrimPrefix(r.URL.Path, "/api/v1/staff/privacy/accounts/"), "/")
		if len(parts) != 2 {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		target, exists := rptPrivacyAccount(s, parts[0])
		if !exists {
			apiError(w, 404, "NOT_FOUND", "account not found", false)
			return
		}
		if a != target && !rptAdmin(s, a) {
			apiError(w, 403, "FORBIDDEN", "account authority required", false)
			return
		}
		d, deleted := rptDeletionRead(s, target)
		switch parts[1] {
		case "profile":
			if !requireMethod(w, r, "GET") {
				return
			}
			if !deleted {
				jsonResponse(w, 200, profileProjection(s.users[target]))
				return
			}
			u := s.users[target]
			jsonResponse(w, 200, map[string]any{"id": u.ID, "tombstone_id": d.TombstoneID, "display_name": u.DisplayName, "email": u.Email, "login_identifier": u.LoginIdentifier, "actor_type": u.ActorType, "active": u.Active, "deletion_status": d.Status})
		case "references":
			if !requireMethod(w, r, "GET") {
				return
			}
			if !deleted {
				apiError(w, 409, "NOT_DELETED", "account is not deleted", false)
				return
			}
			jsonResponse(w, 200, d)
		case "delete":
			if !requireMethod(w, r, "POST") {
				return
			}
			var body struct {
				Confirmed bool `json:"confirmed"`
			}
			if json.NewDecoder(http.MaxBytesReader(w, r.Body, 1048576)).Decode(&body) != nil || !body.Confirmed {
				apiError(w, 422, "CONFIRMATION_REQUIRED", "explicit confirmation required", false)
				return
			}
			if deleted {
				jsonResponse(w, 200, d)
				return
			}
			d = rptDeletion{TombstoneID: rptID(), RecordIDs: []string{}, AuditIDs: []string{}, Status: "completed"}
			account := s.users[target]
			originalEmail := account.Email
			for _, records := range s.records {
				for id, record := range records {
					if record.CreatedBy == target || record.UpdatedBy == target || record.CreatedBy == account.ID || record.UpdatedBy == account.ID {
						d.RecordIDs = append(d.RecordIDs, id)
					}
				}
			}
			for id, record := range s.serviceRequests {
				for _, v := range record.Requester {
					text, isString := v.(string)
					if isString && (text == target || text == account.ID || text == account.Email) {
						d.RecordIDs = append(d.RecordIDs, id)
						break
					}
				}
			}
			for i, e := range s.audit {
				if e.Actor == target || e.Object == target || e.Object == account.ID {
					d.AuditIDs = append(d.AuditIDs, fmt.Sprintf("AE-%012d", i+1))
				}
			}
			sort.Strings(d.RecordIDs)
			sort.Strings(d.AuditIDs)
			account.Active = false
			account.Email = ""
			account.Password = ""
			account.PasswordHash = ""
			account.LoginIdentifier = ""
			account.DisplayName = "Deleted account"
			account.PreferredLanguage = ""
			account.ContactCategory = ""
			account.Department = ""
			account.DepartmentCodes = []string{}
			account.DistrictCodes = []string{}
			account.EmailOptOut = true
			s.users[target] = account
			s.roles[target] = map[string]bool{}
			for token, actor := range s.sessions {
				if actor == target {
					delete(s.sessions, token)
					delete(s.sessionTimes, token)
					delete(s.fedIssued, token)
					delete(s.fedActivity, token)
					delete(s.values, sysFederationClockKey(token))
				}
			}
			for token, reset := range s.resetTokens {
				if reset.Email == target || reset.Email == originalEmail {
					delete(s.resetTokens, token)
				}
			}
			for key := range s.values {
				if strings.HasPrefix(key, target+".") {
					delete(s.values, key)
				}
			}
			raw, _ := json.Marshal(d)
			s.values["rpt.deleted."+target] = string(raw)
			s.saveLocked()
			if _, ok := rptDeletionRead(s, target); !ok || s.users[target].Active {
				apiError(w, 503, "DELETION_FAILED", "deletion could not be committed", true)
				return
			}
			jsonResponse(w, 200, d)
		default:
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
		}
	})
}
