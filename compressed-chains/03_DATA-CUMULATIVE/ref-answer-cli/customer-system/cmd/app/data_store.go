package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"time"
)

type object = map[string]any
type dataState struct {
	Generation string                `json:"generation"`
	Clients    map[string]object     `json:"clients"`
	Operations map[string]object     `json:"operations"`
	Receipts   []object              `json:"receipts"`
	Events     []object              `json:"events"`
	Records    map[string]object     `json:"records"`
	Cursors    map[string]dataCursor `json:"cursors"`
}
type dataCursor struct {
	Binding     string
	Items       []object
	Offset      int
	EventOffset int
	Generated   string
}

func nowUTC() string { return time.Now().UTC().Format(time.RFC3339Nano) }
func opaqueID() string {
	id, e := newSessionToken()
	if e != nil {
		panic("random unavailable")
	}
	return id
}

var decimalInteger = regexp.MustCompile(`^[0-9]+$`)
var quotedVersion = regexp.MustCompile(`^"[0-9]+"$`)

func validateDATAConfig() string {
	if v := validateSYSConfig(); v != "" {
		return v
	}
	if len([]rune(os.Getenv("GATEWAY_SINK_SECRET"))) < 32 {
		return "GATEWAY_SINK_SECRET"
	}
	if strings.TrimSpace(os.Getenv("OAUTH_AUDIENCE")) == "" {
		return "OAUTH_AUDIENCE"
	}
	v := os.Getenv("EXPORT_PAGE_SIZE_DEFAULT")
	n, e := strconv.Atoi(v)
	if e != nil || !decimalInteger.MatchString(v) || n < 1 || n > 100 {
		return "EXPORT_PAGE_SIZE_DEFAULT"
	}
	return ""
}
func (s *state) initData() {
	if s.data.Clients == nil {
		s.data.Clients = map[string]object{"city311-records-office": {"client_id": "city311-records-office", "scopes": []string{"crm.export"}, "active": true, "registered_at": nowUTC(), "version": 1}}
	}
	if s.data.Operations == nil {
		s.data.Operations = map[string]object{}
	}
	if s.data.Records == nil {
		s.data.Records = map[string]object{}
	}
	if s.data.Cursors == nil {
		s.data.Cursors = map[string]dataCursor{}
	}
	if s.data.Events == nil {
		s.data.Events = []object{}
	}
	if s.data.Receipts == nil {
		s.data.Receipts = []object{}
	}
}
func digest(v any) string {
	b, _ := json.Marshal(v)
	h := sha256.Sum256(b)
	return hex.EncodeToString(h[:])
}

// All persisted product representations pass through this change tracker in the
// same SQL transaction as the existing records. Only metadata enters the log.
func (s *state) syncDataLocked() {
	s.initData()
	now := nowUTC()
	live := map[string]bool{}
	track := func(model, key string, payload any, created string) object {
		k := model + "/" + key
		live[k] = true
		old, exists := s.data.Records[k]
		hash := digest(payload)
		if !exists {
			if created == "" {
				created = s.legacyCreated[k]
			}
			if created == "" {
				created = now
			}
			id := opaqueID()
			if model == "account" || model == "audit_event" || model == "attachment" || model == "operation" || model == "sink_message" {
				id = key
			}
			old = object{"id": id, "created_at": created, "updated_at": created, "version": 1, "hash": hash, "model": model}
			s.data.Records[k] = old
		} else if old["hash"] == hash {
			return old
		} else {
			old["hash"] = hash
			old["updated_at"] = now
			old["version"] = number(old["version"]) + 1
		}
		if model != "audit_event" {
			kind := "UPDATED"
			if !exists {
				kind = "CREATED"
			}
			s.appendDomain(model, fmt.Sprint(old["id"]), kind, now)
		}
		return old
	}
	keys := mapKeys(s.users)
	sort.Strings(keys)
	for _, key := range keys {
		u := s.users[key]
		copy := u
		copy.UpdatedAt = ""
		copy.Version = 0
		m := track("account", u.ID, copy, u.CreatedAt)
		m["id"] = u.ID
		u.UpdatedAt = fmt.Sprint(m["updated_at"])
		u.Version = number(m["version"])
		s.users[key] = u
	}
	for _, e := range s.audit {
		m := track("audit_event", e.ID, e, e.Time)
		m["id"] = e.ID
	}
	for _, key := range mapKeys(s.attachments) {
		a := s.attachments[key]
		m := track("attachment", a.ID, a, "")
		m["id"] = a.ID
	}
	keys = mapKeys(s.values)
	sort.Strings(keys)
	for _, key := range keys {
		if strings.HasPrefix(key, "data-rate/") {
			continue
		}
		model := "integration"
		if strings.HasPrefix(key, "content/") {
			model = "publication"
		}
		if strings.HasPrefix(key, "mail/") && key != "mail/credential" {
			model = "mail_delivery"
		}
		track(model, key, s.values[key], "")
	}
	for _, key := range mapKeys(s.data.Clients) {
		track("integration_client", key, s.data.Clients[key], fmt.Sprint(s.data.Clients[key]["registered_at"]))
	}
	for _, key := range mapKeys(s.data.Operations) {
		track("operation", key, s.data.Operations[key], fmt.Sprint(s.data.Operations[key]["created_at"]))
	}
	for _, v := range s.data.Receipts {
		track("sink_message", fmt.Sprint(v["receipt_id"]), v, fmt.Sprint(v["received_at"]))
	}
	for k, m := range s.data.Records {
		if !live[k] {
			s.appendDomain(fmt.Sprint(m["model"]), fmt.Sprint(m["id"]), "DELETED", now)
			delete(s.data.Records, k)
		}
	}
}
func (s *state) appendDomain(model, id, kind, instant string) {
	s.data.Events = append(s.data.Events, object{"event_id": opaqueID(), "resource_type": model, "resource_id": id, "change_kind": kind, "actor": s.dataActor(), "occurred_at": instant})
}
func (s *state) dataActor() string {
	if s.currentActor != "" {
		return s.currentActor
	}
	return "system"
}
func number(v any) int {
	switch n := v.(type) {
	case int:
		return n
	case float64:
		return int(n)
	case json.Number:
		i, _ := strconv.Atoi(string(n))
		return i
	}
	return 0
}
func accountExport(u user) object {
	var login, category, opt any
	if u.LoginIdentifier != "" {
		login = u.LoginIdentifier
	}
	if u.ActorType == "constituent" {
		category = u.ContactCategory
		opt = u.EmailOptOut
	}
	updated := u.UpdatedAt
	if updated == "" {
		updated = u.CreatedAt
	}
	return object{"account_id": u.ID, "actor_type": u.ActorType, "login_identifier": login, "email": u.Email, "display_name": u.DisplayName, "preferred_language": u.PreferredLanguage, "active": u.Active, "roles": append([]string{}, u.Roles...), "department_codes": append([]string{}, u.Departments...), "district_codes": append([]string{}, u.Districts...), "contact_category": category, "email_opt_out": opt, "created_at": u.CreatedAt, "updated_at": updated}
}
func auditExport(e auditEvent) object {
	var actor any
	if e.Actor != "" {
		actor = e.Actor
	}
	return object{"event_id": e.ID, "entity_type": e.EntityType, "entity_id": e.Object, "event_type": e.Action, "actor_type": e.ActorType, "actor_id": actor, "occurred_at": e.Time, "source_channel": e.Source, "correlation_id": e.Correlation, "before_values": e.Before, "after_values": e.After}
}

type modelField struct {
	Name     string `json:"name"`
	Type     string `json:"type"`
	Required bool   `json:"required"`
	Unique   bool   `json:"unique"`
}
type dataModel struct {
	Key    string       `json:"model_key"`
	Fields []modelField `json:"fields"`
}

func declaredModels() []dataModel {
	specs := map[string]string{
		"account":            "account_id:REFERENCE actor_type:TEXT login_identifier:TEXT email:TEXT display_name:TEXT preferred_language:TEXT active:BOOLEAN roles:JSON department_codes:JSON district_codes:JSON contact_category:TEXT email_opt_out:BOOLEAN",
		"audit_event":        "event_id:REFERENCE entity_type:TEXT entity_id:REFERENCE event_type:TEXT actor_type:TEXT actor_id:REFERENCE occurred_at:DATETIME source_channel:TEXT correlation_id:TEXT before_values:JSON after_values:JSON",
		"publication":        "kind:TEXT key:TEXT draft:JSON published:JSON history:JSON",
		"integration":        "key:TEXT configuration:JSON",
		"integration_client": "client_id:TEXT scopes:JSON active:BOOLEAN registered_at:DATETIME",
		"mail_delivery":      "delivery_id:REFERENCE status:TEXT attempts:INTEGER payload:JSON",
		"attachment":         "attachment_id:REFERENCE owner:REFERENCE name:TEXT media_type:TEXT expires_at:DATETIME",
		"operation":          "operation_id:REFERENCE kind:TEXT status:TEXT progress:INTEGER result:JSON error:JSON",
		"sink_message":       "receipt_id:REFERENCE message_id:TEXT received_at:DATETIME outcome:TEXT",
		"domain_event":       "event_id:REFERENCE resource_type:TEXT resource_id:REFERENCE change_kind:TEXT actor:REFERENCE occurred_at:DATETIME",
	}
	out := []dataModel{}
	keys := mapKeys(specs)
	sort.Strings(keys)
	for _, key := range keys {
		m := dataModel{Key: key, Fields: []modelField{{"id", "REFERENCE", true, true}, {"created_at", "DATETIME", true, false}, {"updated_at", "DATETIME", true, false}, {"version", "INTEGER", true, false}}}
		for _, f := range strings.Fields(specs[key]) {
			p := strings.Split(f, ":")
			m.Fields = append(m.Fields, modelField{p[0], p[1], !intersect([]string{p[0]}, []string{"actor_id", "contact_category", "email_opt_out", "login_identifier", "key", "published", "history", "result", "error", "message_id"}), p[0] == "email" || p[0] == "login_identifier" || strings.HasSuffix(p[0], "_id") && p[0] != "actor_id" && p[0] != "entity_id" && p[0] != "resource_id"})
		}
		out = append(out, m)
	}
	return out
}
func validTyped(t string, v any) bool {
	if v == nil {
		return false
	}
	switch t {
	case "TEXT", "REFERENCE":
		_, ok := v.(string)
		return ok
	case "INTEGER":
		switch n := v.(type) {
		case int:
			return true
		case float64:
			return n == float64(int64(n))
		case json.Number:
			_, e := strconv.ParseInt(string(n), 10, 64)
			return e == nil
		}
	case "DECIMAL":
		switch v.(type) {
		case float64, float32, int, int64, json.Number:
		default:
			return false
		}
		n, e := strconv.ParseFloat(fmt.Sprint(v), 64)
		return e == nil && !math.IsNaN(n) && !math.IsInf(n, 0)
	case "BOOLEAN":
		_, ok := v.(bool)
		return ok
	case "DATE":
		_, e := time.Parse("2006-01-02", fmt.Sprint(v))
		return e == nil
	case "DATETIME":
		_, e := time.Parse(time.RFC3339Nano, fmt.Sprint(v))
		return e == nil
	case "JSON":
		_, e := json.Marshal(v)
		return e == nil
	}
	return false
}
