package main

import (
	"context"
	"crypto/sha256"
	"database/sql"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"math"
	"net/http"
	"reflect"
	"sort"
	"strconv"
	"strings"
	"time"
)

type dataModelField struct {
	Name     string `json:"name"`
	Type     string `json:"type"`
	Required bool   `json:"required"`
	Unique   bool   `json:"unique"`
}
type dataModel struct {
	Key    string           `json:"key"`
	Fields []dataModelField `json:"fields"`
}

func declaredDATAModels() []dataModel {
	definitions := map[string][]string{
		"account":            {"email:TEXT!", "login_identifier:TEXT!", "display_name:TEXT", "actor_type:TEXT", "preferred_language:TEXT", "active:BOOLEAN", "roles:JSON", "department_codes:JSON", "district_codes:JSON", "contact_category:TEXT?", "email_opt_out:BOOLEAN?"},
		"audit_event":        {"entity_type:TEXT", "entity_id:TEXT", "event_type:TEXT", "actor_type:TEXT", "actor_id:REFERENCE?", "occurred_at:DATETIME", "source_channel:TEXT", "correlation_id:TEXT", "before_values:JSON", "after_values:JSON"},
		"publication":        {"kind:TEXT", "key:TEXT?", "draft:JSON", "published:JSON?", "history:JSON", "business_updated_at:DATETIME"},
		"integration":        {"kind:TEXT", "configuration:JSON", "rotation:TEXT"},
		"integration_client": {"client_id:TEXT!", "active:BOOLEAN", "granted_scopes:JSON", "registered_at:DATETIME"},
		"mail_delivery":      {"delivery_id:TEXT!", "state:TEXT", "attempts:INTEGER", "outcome:TEXT", "recipient:JSON"},
		"attachment":         {"attachment_id:TEXT!", "owner_id:REFERENCE", "filename:TEXT", "media_type:TEXT", "expires_at:DATETIME"},
		"operation":          {"operation_id:TEXT!", "kind:TEXT", "status:TEXT", "progress:INTEGER", "result:JSON?", "error:JSON?", "actor:REFERENCE", "model:TEXT", "record_count:INTEGER"},
		"sink_message":       {"receipt_id:TEXT!", "sink_key:TEXT", "message_id:TEXT?", "outcome:TEXT", "received_at:DATETIME"},
		"domain_event":       {"event_id:TEXT!", "resource_type:TEXT", "resource_id:REFERENCE", "change_kind:TEXT", "actor:JSON?", "occurred_at:DATETIME"},
		"reminder":           {"values:JSON"},
		"queue":              {"values:JSON"},
	}
	keys := mapKeys(definitions)
	sort.Strings(keys)
	models := []dataModel{}
	for _, key := range keys {
		fields := []dataModelField{{"id", "TEXT", true, true}, {"created_at", "DATETIME", true, false}, {"updated_at", "DATETIME", true, false}, {"version", "INTEGER", true, false}}
		for _, spec := range definitions[key] {
			parts := strings.Split(spec, ":")
			fields = append(fields, dataModelField{parts[0], strings.TrimRight(parts[1], "!?"), !strings.HasSuffix(parts[1], "?"), strings.HasSuffix(parts[1], "!")})
		}
		models = append(models, dataModel{key, fields})
	}
	return models
}
func dataTypeValid(kind string, value any) bool {
	switch kind {
	case "TEXT", "REFERENCE":
		_, ok := value.(string)
		return ok
	case "INTEGER":
		switch v := value.(type) {
		case int, int64, uint64:
			return true
		case float64:
			return !math.IsInf(v, 0) && !math.IsNaN(v) && math.Trunc(v) == v
		case json.Number:
			_, e := v.Int64()
			return e == nil
		}
		return false
	case "DECIMAL":
		switch v := value.(type) {
		case int, int64:
			return true
		case float64:
			return !math.IsInf(v, 0) && !math.IsNaN(v)
		case json.Number:
			_, e := strconv.ParseFloat(string(v), 64)
			return e == nil
		}
		return false
	case "BOOLEAN":
		_, ok := value.(bool)
		return ok
	case "DATE":
		v, ok := value.(string)
		if !ok {
			return false
		}
		_, e := time.Parse("2006-01-02", v)
		return e == nil
	case "DATETIME":
		v, ok := value.(string)
		if !ok {
			return false
		}
		_, e := time.Parse(time.RFC3339Nano, v)
		return e == nil
	case "JSON":
		_, e := json.Marshal(value)
		return e == nil
	}
	return false
}
func validateDATARecord(record dataRecord, model dataModel) error {
	for _, field := range model.Fields {
		v, ok := record.Fields[field.Name]
		switch field.Name {
		case "id":
			v, ok = record.ID, true
		case "created_at":
			v, ok = record.CreatedAt, true
		case "updated_at":
			v, ok = record.UpdatedAt, true
		case "version":
			v, ok = record.Version, true
		}
		if (!ok || v == nil) && !field.Required {
			continue
		}
		if !ok || v == nil || !dataTypeValid(field.Type, v) {
			return fmt.Errorf("invalid %s field %s", record.Model, field.Name)
		}
	}
	return nil
}
func dataAuditFields(e auditEvent) map[string]any {
	var actor any
	if e.Actor != "" {
		actor = e.Actor
	}
	before, after := e.Before, e.After
	if before == nil {
		before = map[string]any{}
	}
	if after == nil {
		after = map[string]any{}
	}
	return map[string]any{"entity_type": e.EntityType, "entity_id": e.Object, "event_type": e.Action, "actor_type": e.ActorType, "actor_id": actor, "occurred_at": e.Time, "source_channel": e.Source, "correlation_id": e.Correlation, "before_values": before, "after_values": after}
}
func dataAccountFields(u user) map[string]any {
	var category, optOut any
	if u.ActorType == "constituent" {
		category = u.ContactCategory
		optOut = u.EmailOptOut
	}
	return map[string]any{"email": u.Email, "login_identifier": u.LoginIdentifier, "display_name": u.DisplayName, "actor_type": u.ActorType, "preferred_language": u.PreferredLanguage, "active": u.Active, "roles": append([]string{}, u.Roles...), "department_codes": append([]string{}, u.Departments...), "district_codes": append([]string{}, u.Districts...), "contact_category": category, "email_opt_out": optOut}
}

// The DAL is the only product commit boundary. The existing SYS encodings are
// retained as its storage adapter; typed records and events commit beside them.
// No public route can release an acknowledged write before this transaction.
func (s *state) prepareDATARecordsLocked() error {
	s.ensureDATAStateLocked()
	now := time.Now().UTC().Format(time.RFC3339Nano)
	current := map[string]dataRecord{}
	add := func(model, key, id, created string, fields map[string]any) {
		prior, exists := s.data.Records[model+"/"+key]
		if exists {
			id, created = prior.ID, prior.CreatedAt
		}
		if id == "" {
			id, _ = newSessionToken()
		}
		if created == "" {
			created = now
		}
		r := dataRecord{ID: id, Model: model, Key: key, CreatedAt: created, UpdatedAt: created, Version: 1, Fields: dataObject(fields)}
		if exists {
			r.UpdatedAt, r.Version = prior.UpdatedAt, prior.Version
			if !reflect.DeepEqual(prior.Fields, r.Fields) {
				r.UpdatedAt = now
				r.Version++
			}
		}
		current[model+"/"+key] = r
	}
	for email, u := range s.users {
		if u.ID == "" {
			u.ID, _ = newSessionToken()
		}
		if u.CreatedAt == "" {
			u.CreatedAt = now
		}
		if u.PreferredLanguage == "" {
			u.PreferredLanguage = "EN"
		}
		if u.ActorType == "" {
			u.ActorType = "staff"
		}
		privateAccount := u
		privateAccount.Version = 0
		privateAccount.UpdatedAt = ""
		bindings := []string{}
		for key, value := range s.values {
			if strings.HasPrefix(key, "identity/binding/") && value == email {
				bindings = append(bindings, key)
			}
		}
		sort.Strings(bindings)
		encoded, _ := json.Marshal(struct {
			Account     user
			Permissions map[string]bool
			Bindings    []string
		}{privateAccount, s.roles[email], bindings})
		digest := sha256.Sum256(encoded)
		contentDigest := hex.EncodeToString(digest[:])
		if prior, exists := s.data.Records["account/"+email]; exists && prior.ContentDigest == contentDigest {
			current["account/"+email] = prior
			u.Version, u.UpdatedAt = prior.Version, prior.UpdatedAt
			s.users[email] = u
			continue
		}
		add("account", email, u.ID, u.CreatedAt, dataAccountFields(u))
		rec := current["account/"+email]
		rec.ContentDigest = contentDigest
		if prior, exists := s.data.Records["account/"+email]; exists && prior.ContentDigest != rec.ContentDigest && rec.Version == prior.Version {
			rec.Version++
			rec.UpdatedAt = now
		}
		current["account/"+email] = rec
		u.Version, u.UpdatedAt = rec.Version, rec.UpdatedAt
		s.users[email] = u
	}
	for _, e := range s.audit {
		add("audit_event", e.ID, e.ID, e.Time, dataAuditFields(e))
	}
	for key, value := range s.values {
		if strings.HasPrefix(key, "legacy-setting/") {
			add("integration", key, "", "", map[string]any{"kind": "LEGACY_SETTING", "configuration": map[string]any{"key": strings.TrimPrefix(key, "legacy-setting/"), "value": value}, "rotation": ""})
		}
		if strings.HasPrefix(key, "content/") {
			var v storedContentRecord
			if json.Unmarshal([]byte(value), &v) != nil {
				return errors.New("invalid publication record")
			}
			created := v.Record.UpdatedAt
			if len(v.History) > 0 {
				created = v.History[0].PublishedAt
			}
			add("publication", key, "", created, map[string]any{"kind": v.Record.Kind, "key": v.Record.Key, "draft": v.Record.Draft, "published": v.Record.Published, "history": append([]contentPublication{}, v.History...), "business_updated_at": v.Record.UpdatedAt})
			rec := current["publication/"+key]
			rec.Version = max(rec.Version, v.Record.Version)
			current["publication/"+key] = rec
		}
		if strings.HasPrefix(key, "mail/") {
			var v mailDelivery
			if json.Unmarshal([]byte(value), &v) == nil && v.ID != "" {
				add("mail_delivery", v.ID, v.ID, v.CreatedAt.UTC().Format(time.RFC3339Nano), map[string]any{"delivery_id": v.ID, "state": v.State, "attempts": v.Attempts, "outcome": v.Outcome, "recipient": append([]string{}, v.Message.Recipients...)})
			}
		}
	}
	identity := s.identityConfigurationLocked()
	add("integration", "identity", "", "", map[string]any{"kind": "IDENTITY", "configuration": identityPublicConfiguration(identity), "rotation": s.values["identity/integration-rotation/identity"]})
	add("integration", "mail", "", "", map[string]any{"kind": "MAIL", "configuration": map[string]any{"enabled": true}, "rotation": s.values["identity/integration-rotation/mail"]})
	for key, v := range s.data.Clients {
		add("integration_client", key, "", v.RegisteredAt, map[string]any{"client_id": v.ID, "active": v.Active, "granted_scopes": v.Scopes, "registered_at": v.RegisteredAt})
		v.Version = current["integration_client/"+key].Version
		s.data.Clients[key] = v
	}
	for _, group := range []struct {
		model   string
		records []map[string]string
	}{{"reminder", s.reminders}, {"queue", s.queues}} {
		for _, item := range group.records {
			if item["id"] == "" {
				item["id"], _ = newSessionToken()
			}
			values := map[string]string{}
			for key, value := range item {
				if key != "id" && key != "created_at" && key != "updated_at" && key != "version" {
					values[key] = value
				}
			}
			add(group.model, item["id"], item["id"], item["created_at"], map[string]any{"values": values})
			record := current[group.model+"/"+item["id"]]
			item["created_at"], item["updated_at"] = record.CreatedAt, record.UpdatedAt
		}
	}
	for key, v := range s.attachments {
		add("attachment", key, v.ID, "", map[string]any{"attachment_id": v.ID, "owner_id": v.Owner, "filename": v.Name, "media_type": v.MediaType, "expires_at": v.ExpiresAt.UTC().Format(time.RFC3339Nano)})
	}
	for key, v := range s.data.Imports {
		add("operation", key, v.OperationID, v.CreatedAt, map[string]any{"operation_id": v.OperationID, "kind": v.Kind, "status": v.Status, "progress": v.Progress, "result": v.Result, "error": v.Error, "actor": v.Actor, "model": v.Model, "record_count": v.RecordCount})
	}
	for _, v := range s.data.Receipts {
		add("sink_message", v.ReceiptID, v.ReceiptID, v.ReceivedAt, map[string]any{"receipt_id": v.ReceiptID, "sink_key": v.SinkKey, "message_id": v.MessageID, "outcome": v.Outcome, "received_at": v.ReceivedAt})
	}
	keys := mapKeys(current)
	sort.Strings(keys)
	for _, key := range keys {
		r := current[key]
		old, exists := s.data.Records[key]
		if r.Model == "audit_event" || r.Model == "domain_event" {
			continue
		}
		if !exists || old.Version != r.Version || !reflect.DeepEqual(old.Fields, r.Fields) {
			kind := "UPDATED"
			if !exists {
				kind = "CREATED"
			}
			s.appendDATAEvent(r, kind, now)
		}
	}
	oldKeys := mapKeys(s.data.Records)
	sort.Strings(oldKeys)
	for _, key := range oldKeys {
		old := s.data.Records[key]
		if _, exists := current[key]; !exists && old.Model != "audit_event" && old.Model != "domain_event" {
			s.appendDATAEvent(old, "DELETED", now)
		}
	}
	for _, event := range s.data.Events {
		if prior, exists := s.data.Records["domain_event/"+event.ID]; exists {
			current["domain_event/"+event.ID] = prior
			continue
		}
		add("domain_event", event.ID, event.ID, event.OccurredAt, dataObject(event))
	}
	models := map[string]dataModel{}
	for _, m := range declaredDATAModels() {
		models[m.Key] = m
	}
	unique := map[string]map[string]bool{}
	for _, r := range current {
		m := models[r.Model]
		if err := validateDATARecord(r, m); err != nil {
			return err
		}
		for _, f := range m.Fields {
			if !f.Unique || f.Name == "id" {
				continue
			}
			v := r.Fields[f.Name]
			if v == nil || v == "" {
				continue
			}
			key := m.Key + "/" + f.Name
			if unique[key] == nil {
				unique[key] = map[string]bool{}
			}
			b, _ := json.Marshal(v)
			if unique[key][string(b)] {
				return fmt.Errorf("duplicate %s", key)
			}
			unique[key][string(b)] = true
		}
	}
	s.data.Records = current
	return nil
}
func (s *state) appendDATAEvent(record dataRecord, kind, now string) {
	id, _ := newSessionToken()
	var actor any
	if s.requestActor != "" {
		actor = s.requestActor
		if u, ok := s.users[s.requestActor]; ok {
			actor = u.ID
		}
	}
	s.data.Events = append(s.data.Events, domainEvent{id, record.Model, record.ID, kind, actor, now})
}
func (s *state) writeDATARecords(ctx context.Context, tx *sql.Tx, previous map[string]dataRecord) error {
	records := make([]dataRecord, 0, len(s.data.Records))
	ids := make([]string, 0, len(s.data.Records))
	for key, record := range s.data.Records {
		old, exists := previous[key]
		if !exists || old.Version != record.Version {
			records = append(records, record)
		}
		ids = append(ids, record.ID)
	}
	encoded, err := json.Marshal(records)
	if err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, `INSERT INTO data_records(model,source_key,id,created_at,updated_at,version,fields)
        SELECT model,key,id,created_at::timestamptz,updated_at::timestamptz,version,fields
        FROM jsonb_to_recordset($1::jsonb) AS row(model text,key text,id text,created_at text,updated_at text,version bigint,fields jsonb)
        ON CONFLICT(model,source_key) DO UPDATE SET updated_at=EXCLUDED.updated_at,version=EXCLUDED.version,fields=EXCLUDED.fields
        WHERE data_records.version <> EXCLUDED.version OR data_records.fields IS DISTINCT FROM EXCLUDED.fields`, string(encoded)); err != nil {
		return err
	}
	if _, err = tx.ExecContext(ctx, `DELETE FROM data_records WHERE NOT(id=ANY($1::text[]))`, ids); err != nil {
		return err
	}
	events := []domainEvent{}
	for _, event := range s.data.Events {
		if _, exists := previous["domain_event/"+event.ID]; !exists {
			events = append(events, event)
		}
	}
	encoded, err = json.Marshal(events)
	if err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO data_events(id,payload) SELECT value->>'event_id',value FROM jsonb_array_elements($1::jsonb) ON CONFLICT(id) DO NOTHING`, string(encoded))
	return err
}
func init() { registrations = append(registrations, registerDATAModels) }
func registerDATAModels(s *state, mux routeRegistrar) {
	mux.HandleFunc("/api/gateway/models", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		if _, ok := dataAdminLocked(w, r, s); !ok {
			return
		}
		jsonResponse(w, 200, map[string]any{"models": declaredDATAModels()})
	})
}

// Discover committed work without loading the whole business snapshot on every
// idle tick. This also sees work committed by another application process.
func (s *state) hasPendingDATAWork(model, field string, statuses []string) bool {
	if s.db == nil {
		return true
	}
	base := s.ctx
	if base == nil {
		base = context.Background()
	}
	ctx, cancel := context.WithTimeout(base, 3*time.Second)
	defer cancel()
	var pending bool
	err := s.db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM data_records WHERE model=$1 AND fields->>$2=ANY($3::text[]))`, model, field, statuses).Scan(&pending)
	return err == nil && pending
}
