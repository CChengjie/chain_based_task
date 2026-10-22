package main

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"os"
	"reflect"
	"time"
)

// The worker owns a separate advisory-lock transaction through SMTP and through
// any retry of its result commit. It never holds the business transaction open
// over network I/O, and another process cannot resend an uncommitted result.
func (s *state) processDatabaseMailDue() {
	s.mailMu.Lock()
	defer s.mailMu.Unlock()
	base := s.ctx
	if base == nil {
		base = context.Background()
	}
	if acquired, err := s.acquireMailGuard(base); err != nil || !acquired {
		if err != nil {
			s.mailDatabaseError(err)
		}
		return
	}
	defer func() {
		pending := s.mailResult != nil
		if !pending || base.Err() != nil {
			_ = s.mailGuard.Rollback()
			s.mailGuard = nil
		}
	}()
	pending := s.mailResult
	if pending != nil {
		if err := s.commitDatabaseMail(pending); err != nil {
			s.mailDatabaseError(err)
			return
		}
		s.mailResult = nil
		return
	}

	// A nil result claims one currently due record and durably increments its
	// attempt count. The short transaction touches no unrelated business rows.
	delivery, password, err := s.claimDatabaseMail()
	if err != nil {
		s.mailDatabaseError(err)
		return
	}
	if delivery.ID == "" {
		return
	}
	if delivery.State != "PENDING" {
		return
	}
	err = sendMailMessageWithPassword(base, delivery.Message, delivery.Key, password)
	if err == nil {
		delivery.State, delivery.Outcome = "ACCEPTED", "ACCEPTED"
	} else if delivery.Attempts >= 3 || !retryableMailError(err) {
		delivery.State, delivery.Outcome = "FAILED", mailFailureCode(err)
	} else {
		delivery.NextAttempt = time.Now().Add(mailRetryDelay(delivery.Attempts))
	}
	if err := s.commitDatabaseMail(&delivery); err != nil {
		s.mailResult = &delivery
		s.mailDatabaseError(err)
	}
}

func (s *state) acquireMailGuard(base context.Context) (bool, error) {
	check := func(tx *sql.Tx) (bool, error) {
		ctx, cancel := context.WithTimeout(base, 3*time.Second)
		defer cancel()
		var acquired bool
		err := tx.QueryRowContext(ctx, `SELECT pg_try_advisory_xact_lock(3112026,4)`).Scan(&acquired)
		return acquired, err
	}
	if s.mailGuard != nil {
		if acquired, err := check(s.mailGuard); err == nil && acquired {
			return true, nil
		}
		// A PostgreSQL restart or cancelled context invalidates the old lock.
		_ = s.mailGuard.Rollback()
		s.mailGuard = nil
	}
	guard, err := s.db.BeginTx(base, nil)
	if err != nil {
		return false, err
	}
	acquired, err := check(guard)
	if err != nil || !acquired {
		_ = guard.Rollback()
		return false, err
	}
	s.mailGuard = guard
	return true, nil
}

func (s *state) mailDatabaseError(err error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.dbErr = err
}

func (s *state) beginMailTransaction(ctx context.Context) (*sql.Tx, error) {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return nil, err
	}
	lockContext, cancel := context.WithTimeout(ctx, 3*time.Second)
	_, err = tx.ExecContext(lockContext, `SELECT pg_advisory_xact_lock(3112026,3)`)
	cancel()
	if err != nil {
		_ = tx.Rollback()
		return nil, err
	}
	return tx, nil
}

func (s *state) claimDatabaseMail() (mailDelivery, string, error) {
	ctx, cancel := s.operationContext()
	defer cancel()
	tx, err := s.beginMailTransaction(ctx)
	if err != nil {
		return mailDelivery{}, "", err
	}
	defer tx.Rollback()
	rows, err := tx.QueryContext(ctx, `SELECT r.payload FROM data_records d
        JOIN sys_records r ON r.id='mail/' || d.source_key
        WHERE d.model='mail_delivery' AND d.fields->>'state'='PENDING' ORDER BY d.created_at,d.id`)
	if err != nil {
		return mailDelivery{}, "", err
	}
	var delivery mailDelivery
	for rows.Next() {
		var encoded []byte
		var value string
		if err = rows.Scan(&encoded); err != nil {
			break
		}
		if err = json.Unmarshal(encoded, &value); err != nil {
			break
		}
		var candidate mailDelivery
		if err = json.Unmarshal([]byte(value), &candidate); err != nil {
			break
		}
		if candidate.ID != "" && !time.Now().Before(candidate.NextAttempt) {
			delivery = candidate
			break
		}
	}
	if err == nil {
		err = rows.Err()
	}
	_ = rows.Close()
	if err != nil || delivery.ID == "" {
		return mailDelivery{}, "", err
	}
	password := os.Getenv("MAIL_SMTP_PASSWORD")
	var credential []byte
	if err = tx.QueryRowContext(ctx, `SELECT payload FROM sys_records WHERE id='mail/credential'`).Scan(&credential); err == nil {
		if err = json.Unmarshal(credential, &password); err != nil {
			return mailDelivery{}, "", err
		}
	} else if !errors.Is(err, sql.ErrNoRows) {
		return mailDelivery{}, "", err
	}
	if delivery.Attempts >= 3 {
		delivery.State, delivery.Outcome = "FAILED", "ATTEMPTS_EXHAUSTED"
	} else {
		delivery.Attempts++
	}
	if err := s.writeDatabaseMail(ctx, tx, delivery); err != nil {
		return mailDelivery{}, "", err
	}
	return delivery, password, nil
}

func (s *state) commitDatabaseMail(delivery *mailDelivery) error {
	ctx, cancel := s.operationContext()
	defer cancel()
	tx, err := s.beginMailTransaction(ctx)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	return s.writeDatabaseMail(ctx, tx, *delivery)
}

// Update the legacy adapter, typed DAL record, domain event and terminal audit
// atomically. Patch only these keys in metadata; never rewrite a sparse state or
// delete unrelated records. Existing identities, creation times and versions
// are taken from PostgreSQL after acquiring the shared business lock.
func (s *state) writeDatabaseMail(ctx context.Context, tx *sql.Tx, delivery mailDelivery) error {
	var record dataRecord
	var fields, encoded, metadata []byte
	var id string
	var version int
	if err := tx.QueryRowContext(ctx, `SELECT d.id,d.version,d.fields,m.payload#>ARRAY['data','records','mail_delivery/' || d.source_key]
        FROM data_records d JOIN sys_records m ON m.id='__metadata'
        WHERE d.model='mail_delivery' AND d.source_key=$1`, delivery.ID).Scan(&id, &version, &fields, &metadata); err != nil {
		return err
	}
	if err := json.Unmarshal(metadata, &record); err != nil {
		return err
	}
	if record.ID != id || record.Version != version || record.Model != "mail_delivery" || record.Key != delivery.ID {
		return errors.New("mail record representations disagree")
	}
	if err := json.Unmarshal(fields, &record.Fields); err != nil {
		return err
	}
	if err := tx.QueryRowContext(ctx, `SELECT payload FROM sys_records WHERE id=$1`, "mail/"+delivery.ID).Scan(&encoded); err != nil {
		return err
	}
	var value string
	var previous mailDelivery
	if err := json.Unmarshal(encoded, &value); err != nil {
		return err
	}
	if err := json.Unmarshal([]byte(value), &previous); err != nil {
		return err
	}
	var actor user
	if err := tx.QueryRowContext(ctx, `SELECT payload FROM sys_accounts WHERE id=$1`, delivery.Actor).Scan(&encoded); err == nil {
		if err := json.Unmarshal(encoded, &actor); err != nil {
			return err
		}
	} else if !errors.Is(err, sql.ErrNoRows) {
		return err
	}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	patch := map[string]dataRecord{}
	events := []domainEvent{}
	nextFields := dataObject(map[string]any{"delivery_id": delivery.ID, "state": delivery.State, "attempts": delivery.Attempts, "outcome": delivery.Outcome, "recipient": append([]string{}, delivery.Message.Recipients...)})
	if !reflect.DeepEqual(record.Fields, nextFields) {
		record.Fields, record.UpdatedAt, record.Version = nextFields, now, record.Version+1
		id, err := newSessionToken()
		if err != nil {
			return err
		}
		var eventActor any
		if actor.ID != "" {
			eventActor = actor.ID
		}
		event := domainEvent{id, "mail_delivery", record.ID, "UPDATED", eventActor, now}
		events = append(events, event)
		patch["domain_event/"+id] = dataRecord{ID: id, Model: "domain_event", Key: id, CreatedAt: now, UpdatedAt: now, Version: 1, Fields: dataObject(event)}
	}
	patch["mail_delivery/"+delivery.ID] = record
	var terminal *auditEvent
	if delivery.State != "PENDING" && previous.State == "PENDING" {
		auditState := &state{users: map[string]user{delivery.Actor: actor}, requestActive: true, requestID: delivery.Correlation}
		auditState.recordLocked(delivery.Actor, delivery.ID, "mail.delivery_outcome", map[string]string{"delivery_state": delivery.State, "terminal_outcome": delivery.Outcome})
		terminal = &auditState.audit[0]
		terminal.Before = map[string]any{"delivery_state": previous.State, "attempts": previous.Attempts}
		terminal.After["attempts"] = delivery.Attempts
		patch["audit_event/"+terminal.ID] = dataRecord{ID: terminal.ID, Model: "audit_event", Key: terminal.ID, CreatedAt: terminal.Time, UpdatedAt: terminal.Time, Version: 1, Fields: dataAuditFields(*terminal)}
		encoded, _ = json.Marshal(terminal)
		if _, err := tx.ExecContext(ctx, `INSERT INTO sys_audit(id,payload) VALUES($1,$2::jsonb)`, terminal.ID, string(encoded)); err != nil {
			return err
		}
	}
	encoded, err := json.Marshal(delivery)
	if err != nil {
		return err
	}
	value = string(encoded)
	encoded, _ = json.Marshal(value)
	if _, err := tx.ExecContext(ctx, `UPDATE sys_records SET payload=$2::jsonb WHERE id=$1`, "mail/"+delivery.ID, string(encoded)); err != nil {
		return err
	}
	// Scheduling-only changes are private outbox state. The typed fields,
	// versions, timestamps, audit and DATA events already match; rewriting the
	// large metadata snapshot here would delay the next SMTP deadline.
	if len(events) == 0 && terminal == nil {
		return tx.Commit()
	}
	records := make([]dataRecord, 0, len(patch))
	for _, item := range patch {
		records = append(records, item)
	}
	encoded, _ = json.Marshal(records)
	if _, err := tx.ExecContext(ctx, `INSERT INTO data_records(model,source_key,id,created_at,updated_at,version,fields)
        SELECT model,key,id,created_at::timestamptz,updated_at::timestamptz,version,fields
        FROM jsonb_to_recordset($1::jsonb) AS row(model text,key text,id text,created_at text,updated_at text,version bigint,fields jsonb)
        ON CONFLICT(model,source_key) DO UPDATE SET updated_at=EXCLUDED.updated_at,version=EXCLUDED.version,fields=EXCLUDED.fields`, string(encoded)); err != nil {
		return err
	}
	eventJSON, _ := json.Marshal(events)
	if _, err := tx.ExecContext(ctx, `INSERT INTO data_events(id,payload) SELECT value->>'event_id',value FROM jsonb_array_elements($1::jsonb)`, string(eventJSON)); err != nil {
		return err
	}
	patchJSON, _ := json.Marshal(patch)
	result, err := tx.ExecContext(ctx, `UPDATE sys_records SET payload=jsonb_set(jsonb_set(payload,
        '{data,records}',COALESCE(payload#>'{data,records}','{}'::jsonb) || $1::jsonb),
        '{data,events}',COALESCE(payload#>'{data,events}','[]'::jsonb) || $2::jsonb) WHERE id='__metadata'`, string(patchJSON), string(eventJSON))
	if err != nil {
		return err
	}
	if count, err := result.RowsAffected(); err != nil || count != 1 {
		return errors.New("mail metadata commit unavailable")
	}
	return tx.Commit()
}
