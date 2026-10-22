package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"fmt"
	"strings"
)

// PostgreSQL is the registered durable connection for every declared model.
// Compatibility projections and generic records are committed together by the
// repository; no handler can commit an individual table independently.
func (s *state) persistModels(ctx context.Context, tx *sql.Tx) error {
	for _, model := range declaredModels() {
		b, _ := json.Marshal(model.Fields)
		if _, e := tx.ExecContext(ctx, `INSERT INTO data_models(model_key,fields) VALUES($1,$2) ON CONFLICT(model_key) DO UPDATE SET fields=EXCLUDED.fields WHERE data_models.fields IS DISTINCT FROM EXCLUDED.fields`, model.Key, string(b)); e != nil {
			return e
		}
	}
	records := []object{}
	accounts := map[string]user{}
	for _, u := range s.users {
		accounts[u.ID] = u
	}
	audits := map[string]auditEvent{}
	for _, e := range s.audit {
		audits[e.ID] = e
	}
	attachments := map[string]attachment{}
	for _, v := range s.attachments {
		attachments[v.ID] = v
	}
	receipts := map[string]object{}
	for _, v := range s.data.Receipts {
		receipts[fmt.Sprint(v["receipt_id"])] = v
	}

	for key, metadata := range s.data.Records {
		model := fmt.Sprint(metadata["model"])
		sourceKey := strings.TrimPrefix(key, model+"/")
		var payload any
		switch model {

		case "account":
			payload = accountExport(accounts[sourceKey])
		case "audit_event":
			payload = auditExport(audits[sourceKey])
		case "attachment":
			a := attachments[sourceKey]
			payload = object{"attachment_id": a.ID, "owner": a.Owner, "name": a.Name, "media_type": a.MediaType, "expires_at": a.ExpiresAt}

		case "operation":
			payload = operationPublic(s.data.Operations[sourceKey])
		case "integration_client":
			payload = s.data.Clients[sourceKey]
		case "sink_message":
			payload = receiptPublic(receipts[sourceKey])
		case "publication":
			var value storedContentRecord
			_ = json.Unmarshal([]byte(s.values[sourceKey]), &value)
			payload = object{"kind": value.Record.Kind, "key": value.Record.Key, "draft": value.Record.Draft, "published": value.Record.Published, "history": value.History}
		case "mail_delivery":
			var d mailDelivery
			_ = json.Unmarshal([]byte(s.values[sourceKey]), &d)
			payload = object{"delivery_id": d.ID, "status": d.State, "attempts": d.Attempts, "payload": d.Message}
		default:
			payload = object{"key": sourceKey, "configuration": s.values[sourceKey]}
		}
		records = append(records, object{"model_key": model, "id": metadata["id"], "payload": payload, "created_at": metadata["created_at"], "updated_at": metadata["updated_at"], "version": metadata["version"]})
	}
	for _, e := range s.data.Events {
		records = append(records, object{"model_key": "domain_event", "id": e["event_id"], "payload": e, "created_at": e["occurred_at"], "updated_at": e["occurred_at"], "version": 1})
	}
	// Validate every generic projection before any generic record is written.
	models := map[string]dataModel{}
	for _, m := range declaredModels() {
		models[m.Key] = m
	}
	for _, record := range records {
		raw, _ := json.Marshal(record["payload"])
		var values object
		_ = json.Unmarshal(raw, &values)
		for _, field := range models[record["model_key"].(string)].Fields {
			value, exists := values[field.Name]
			if field.Name == "id" || field.Name == "created_at" || field.Name == "updated_at" || field.Name == "version" {
				value = record[field.Name]
				exists = true
			}
			if !exists || value == nil {
				if field.Required {
					return fmt.Errorf("model required field invalid")
				}
				continue
			}
			if !validTyped(field.Type, value) {
				return fmt.Errorf("model field type invalid")
			}
		}
	}
	b, e := json.Marshal(records)
	if e != nil {
		return e
	}
	_, e = tx.ExecContext(ctx, `INSERT INTO data_records(model_key,id,payload,created_at,updated_at,version) SELECT model_key,id,payload,created_at,updated_at,version FROM jsonb_to_recordset($1::jsonb) AS x(model_key text,id text,payload jsonb,created_at timestamptz,updated_at timestamptz,version bigint) ON CONFLICT(model_key,id) DO UPDATE SET payload=EXCLUDED.payload,updated_at=EXCLUDED.updated_at,version=EXCLUDED.version WHERE data_records.payload IS DISTINCT FROM EXCLUDED.payload OR data_records.version<>EXCLUDED.version`, string(b))
	if e != nil {
		return e
	}
	_, e = tx.ExecContext(ctx, `DELETE FROM data_records d WHERE NOT EXISTS (SELECT 1 FROM jsonb_to_recordset($1::jsonb) AS x(model_key text,id text) WHERE x.model_key=d.model_key AND x.id=d.id)`, string(b))
	return e
}
