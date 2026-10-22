package main

import (
	"bytes"
	"c311-ref-stage/migrations"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"maps"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"
)

func (s *state) snapshot() persistedState {
	return persistedState{Data: s.data, Values: s.values, Roles: s.roles, Sessions: s.sessions, SessionTimes: s.sessionTimes, Users: s.users, ResetTokens: s.resetTokens, Attachments: s.attachments, Audit: s.audit, Queues: s.queues, Reminders: s.reminders, Revision: s.revision}
}
func (s *state) operationContext() (context.Context, context.CancelFunc) {
	ctx := s.ctx
	if ctx == nil {
		ctx = context.Background()
	}
	return context.WithTimeout(ctx, 15*time.Second)
}
func boundedPath(pattern string) string {
	if pattern == "" || pattern == "/" || pattern == "/api/" {
		return "unmatched"
	}
	return pattern
}
func safeAuditField(key string) bool {
	key = strings.ToLower(key)
	for _, word := range []string{"password", "secret", "token", "body", "assertion", "authorization", "cookie"} {
		if strings.Contains(key, word) {
			return false
		}
	}
	return true
}

type bufferedResponse struct {
	header http.Header
	code   int
	body   bytes.Buffer
}

func (w *bufferedResponse) Header() http.Header { return w.header }
func (w *bufferedResponse) WriteHeader(code int) {
	if w.code == 0 {
		w.code = code
	}
}
func (w *bufferedResponse) Write(b []byte) (int, error) {
	if w.code == 0 {
		w.code = 200
	}
	return w.body.Write(b)
}

// A response is released only after its records and audit entries commit together.
// The request lock also keeps the in-memory snapshot consistent with PostgreSQL.
func transactionalRequests(s *state, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/healthz" || r.URL.Path == "/readyz" || r.URL.Path == "/metrics" {
			next.ServeHTTP(w, r)
			return
		}
		s.txMu.Lock()
		defer s.txMu.Unlock()
		s.mu.Lock()
		if s.db != nil && !s.ready.Load() {
			s.mu.Unlock()
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		if err := s.beginDATAChangeLocked(r.Context()); err != nil {
			s.mu.Unlock()
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		previous, _ := json.Marshal(s.snapshot())
		previousTimes := maps.Clone(s.sessionTimes)
		s.transactionError = nil
		s.requestID = r.Header.Get("X-Request-Id")
		s.requestActive = true

		s.mu.Unlock()
		out := &bufferedResponse{header: make(http.Header)}
		func() {
			defer func() {
				if recover() != nil {
					s.mu.Lock()
					s.transactionError = errors.New("request processing failed")
					s.mu.Unlock()
				}
			}()
			next.ServeHTTP(out, r)
		}()
		s.mu.Lock()
		err := s.transactionError
		denied := out.code == 401 || out.code == 403
		if denied {
			var old persistedState
			_ = json.Unmarshal(previous, &old)
			s.restore(old)
		}
		if err == nil && !denied {
			ctx, cancel := s.operationContext()
			stop := context.AfterFunc(r.Context(), cancel)
			var unchanged bool
			unchanged, err = s.finishSessionRefreshLocked(ctx, previous, previousTimes)
			if !unchanged {
				err = s.finishDATAChangeLocked(ctx)
			}
			stop()
			cancel()
		} else {
			s.cancelDATAChangeLocked()
		}

		s.requestActive = false

		if err != nil {
			var old persistedState
			_ = json.Unmarshal(previous, &old)
			s.restore(old)
			s.dbErr = err
		}
		s.requestID = ""
		s.mu.Unlock()
		if err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		for key, values := range out.header {
			w.Header()[key] = values
		}
		if out.code == 0 {
			out.code = 200
		}
		w.WriteHeader(out.code)
		_, _ = w.Write(out.body.Bytes())
	})
}

// Requests that only refresh existing sessions need no business-row rewrite.
// Compare the complete persisted state, not the HTTP method, while still holding
// the same transaction and authorization snapshot. Any other change follows the
// ordinary DATA commit path, including its versioning and domain events.
func (s *state) finishSessionRefreshLocked(ctx context.Context, previous []byte, times map[string]sessionLifetime) (bool, error) {
	if s.db == nil || s.tx == nil || len(times) != len(s.sessionTimes) {
		return false, nil
	}
	for token, before := range times {
		after, exists := s.sessionTimes[token]
		if !exists || !after.CreatedAt.Equal(before.CreatedAt) || after.LastUsed.Before(before.LastUsed) {
			return false, nil
		}
	}
	current := s.snapshot()
	current.SessionTimes = times
	encoded, err := json.Marshal(current)
	if err != nil {
		s.cancelDATAChangeLocked()
		return true, err
	}
	if !bytes.Equal(previous, encoded) {
		return false, nil
	}
	defer s.cancelDATAChangeLocked()
	for token, before := range times {
		after := s.sessionTimes[token]
		if after.LastUsed.Equal(before.LastUsed) {
			continue
		}
		encoded, err := json.Marshal(struct {
			Actor    string
			Lifetime sessionLifetime
		}{s.sessions[token], after})
		if err != nil {
			return true, err
		}
		result, err := s.tx.ExecContext(ctx, `UPDATE sys_sessions SET payload=$2::jsonb WHERE id=$1`, token, string(encoded))
		if err != nil {
			return true, err
		}
		if count, err := result.RowsAffected(); err != nil || count != 1 {
			return true, errors.New("session refresh unavailable")
		}
	}
	return true, s.tx.Commit()
}

func initializeDatabase(s *state) {
	for {
		ctx, cancel := s.operationContext()
		err := migrateSYS(ctx, s)
		cancel()
		s.mu.Lock()
		s.dbErr = err
		if err == nil {
			s.ready.Store(true)
		}
		s.mu.Unlock()
		if err == nil {
			return
		}
		if s.ctx != nil && s.ctx.Err() != nil {
			return
		}
		select {
		case <-time.After(500 * time.Millisecond):
		case <-s.stop:
			return
		}
	}
}
func migrateSYS(ctx context.Context, s *state) error {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	entries, err := migrations.Files.ReadDir(".")
	if err != nil {
		return err
	}
	for _, entry := range entries {
		b, e := migrations.Files.ReadFile(entry.Name())
		if e != nil {
			return e
		}
		if _, e = tx.ExecContext(ctx, string(b)); e != nil {
			return e
		}
	}
	if err = tx.Commit(); err != nil {
		return err
	}
	return s.loadDatabase()
}

// The advisory lock is shared by HTTP, CLI, provisioning and workers. Refreshing
// after acquiring it makes the database authoritative across application processes.
func (s *state) beginDATAChangeLocked(ctx context.Context) error {
	if s.db == nil {
		return nil
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	s.tx = tx
	lockContext, cancel := context.WithTimeout(ctx, 3*time.Second)
	_, err = tx.ExecContext(lockContext, `SELECT pg_advisory_xact_lock(3112026,3)`)
	cancel()
	if err == nil {
		err = s.readDatabaseLocked(ctx)
	}
	if err != nil {
		s.cancelDATAChangeLocked()
	}
	return err
}
func (s *state) cancelDATAChangeLocked() {
	if s.tx != nil {
		_ = s.tx.Rollback()
		s.tx = nil
	}
}
func (s *state) finishDATAChangeLocked(ctx context.Context) error {
	err := s.persistWithContext(ctx)
	if s.tx != nil {
		if err == nil {
			err = s.tx.Commit()
			if err == nil {
				s.committedDATARecords = s.data.Records
			}
		} else {
			_ = s.tx.Rollback()
		}
		s.tx = nil
	}
	return err
}
func (s *state) readDatabaseLocked(ctx context.Context) error {
	var data []byte
	err := s.tx.QueryRowContext(ctx, `SELECT payload FROM sys_records WHERE id='__metadata'`).Scan(&data)
	if errors.Is(err, sql.ErrNoRows) {
		err = s.tx.QueryRowContext(ctx, `SELECT payload FROM sys_state WHERE id=1`).Scan(&data)
		if errors.Is(err, sql.ErrNoRows) {
			s.load()
		} else if err != nil {
			return err
		} else {
			var p persistedState
			if err = json.Unmarshal(data, &p); err != nil {
				return err
			}
			s.restore(p)
		}
	} else if err != nil {
		return err
	} else {
		var p persistedState
		if err = json.Unmarshal(data, &p); err != nil {
			return err
		}
		s.restore(p)
	}
	if err == nil && len(data) > 0 {
		var exists bool
		if e := s.tx.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM sys_records WHERE id='__metadata')`).Scan(&exists); e != nil {
			return e
		}
		if exists {
			s.users = map[string]user{}
			s.attachments = map[string]attachment{}
			s.values = map[string]string{}
			s.sessions = map[string]string{}
			s.sessionTimes = map[string]sessionLifetime{}
			s.resetTokens = map[string]resetToken{}
			s.audit = nil
			for _, table := range []string{"sys_accounts", "sys_attachments", "sys_records", "sys_sessions", "sys_reset_tokens", "sys_audit"} {
				query := `SELECT id,payload FROM ` + table
				if table == "sys_records" {
					query += ` WHERE id <> '__metadata'`
				}
				rows, e := s.tx.QueryContext(ctx, query+` ORDER BY id`)
				if e != nil {
					return e
				}
				for rows.Next() {
					var id string
					var b []byte
					if e = rows.Scan(&id, &b); e != nil {
						rows.Close()
						return e
					}
					switch table {
					case "sys_accounts":
						var v user
						e = json.Unmarshal(b, &v)
						s.users[id] = v
					case "sys_attachments":
						var v attachment
						e = json.Unmarshal(b, &v)
						s.attachments[id] = v
					case "sys_records":
						if id == "__metadata" {
							continue
						}
						var v string
						e = json.Unmarshal(b, &v)
						s.values[id] = v
					case "sys_sessions":
						var v struct {
							Actor    string
							Lifetime sessionLifetime
						}
						e = json.Unmarshal(b, &v)
						s.sessions[id] = v.Actor
						s.sessionTimes[id] = v.Lifetime
					case "sys_reset_tokens":
						var v resetToken
						e = json.Unmarshal(b, &v)
						s.resetTokens[id] = v
					case "sys_audit":
						var v auditEvent
						e = json.Unmarshal(b, &v)
						s.audit = append(s.audit, v)
					}
					if e != nil {
						rows.Close()
						return e
					}
				}
				if e = rows.Err(); e != nil {
					rows.Close()
					return e
				}
				rows.Close()
			}
			sort.Slice(s.audit, func(i, j int) bool { return s.audit[i].Time < s.audit[j].Time })
		}
	}
	s.ensureState()
	s.committedDATARecords = s.data.Records
	return nil
}

func (s *state) loadDatabase() error {
	s.mu.Lock()
	defer s.mu.Unlock()
	base := s.ctx
	if base == nil {
		base = context.Background()
	}
	ctx, cancel := context.WithTimeout(base, 60*time.Second)
	defer cancel()
	if err := s.beginDATAChangeLocked(ctx); err != nil {
		return err
	}
	defer s.cancelDATAChangeLocked()
	var err error

	s.ensureState()
	if err = seedDirectoryLocked(s); err != nil {
		return err
	}
	for i := range s.audit {
		e := &s.audit[i]
		if e.ID == "" {
			e.ID, _ = newSessionToken()
		}
		if e.EntityType == "" {
			e.EntityType = strings.Split(e.Action, ".")[0]
		}
		if e.ActorType == "" {
			u := s.users[e.Actor]
			e.ActorType = u.ActorType
			e.Departments = u.Departments
			e.Districts = u.Districts
			if u.ID != "" {
				e.Actor = u.ID
			}
			if e.ActorType == "" {
				e.ActorType = "system"
			}
		}
		if e.Source == "" {
			e.Source = "API"
		}
		if e.Before == nil {
			e.Before = map[string]any{}
		}
		if e.After == nil {
			e.After = map[string]any{}
		}
		for key, value := range e.Metadata {
			if safeAuditField(key) {
				e.After[key] = value
			}
		}
		e.Metadata = nil
	}

	initSYSContentLocked(s)
	s.ensureDATAStateLocked()
	// Reconcile the typed tables from the committed legacy representation once
	// at startup, including records written by earlier DATA implementations.
	s.committedDATARecords = nil
	return s.finishDATAChangeLocked(ctx)
}

func (s *state) persistLocked() error {
	ctx, cancel := s.operationContext()
	defer cancel()
	return s.persistWithContext(ctx)
}

func (s *state) persistWithContext(ctx context.Context) error {
	previousRecords := s.committedDATARecords
	if err := s.prepareDATARecordsLocked(); err != nil {
		return err
	}
	var err error
	if s.db == nil {
		data, encodeErr := json.Marshal(s.snapshot())
		if encodeErr != nil {
			return encodeErr
		}
		if s.dataPath == "" {
			return nil
		}
		if err = os.MkdirAll(s.dataPath, 0700); err != nil {
			return err
		}
		return os.WriteFile(filepath.Join(s.dataPath, "state.json"), data, 0600)
	}
	tx := s.tx
	owned := tx == nil
	if owned {
		tx, err = s.db.BeginTx(ctx, nil)
		if err != nil {
			return err
		}
		defer tx.Rollback()
	}
	// Legacy sys_state is read only: all future writes use the new record tables.
	rowsByTable := map[string][]map[string]any{}
	put := func(table, id string, value any) error {
		rowsByTable[table] = append(rowsByTable[table], map[string]any{"id": id, "payload": value})
		return nil
	}
	metadata := persistedState{Data: s.data, Roles: s.roles, Queues: s.queues, Reminders: s.reminders, Revision: s.revision}
	if err = put("sys_records", "__metadata", metadata); err != nil {
		return err
	}
	for id, v := range s.users {
		if old, exists := previousRecords["account/"+id]; exists && old.Version == s.data.Records["account/"+id].Version {
			continue
		}
		if err = put("sys_accounts", id, v); err != nil {
			return err
		}
	}
	for id, v := range s.attachments {
		if err = put("sys_attachments", id, v); err != nil {
			return err
		}
	}
	for id, v := range s.values {
		if err = put("sys_records", id, v); err != nil {
			return err
		}
	}
	for id, actor := range s.sessions {
		if err = put("sys_sessions", id, struct {
			Actor    string
			Lifetime sessionLifetime
		}{actor, s.sessionTimes[id]}); err != nil {
			return err
		}
	}
	for id, v := range s.resetTokens {
		if err = put("sys_reset_tokens", id, v); err != nil {
			return err
		}
	}
	for table, keys := range map[string][]string{"sys_sessions": mapKeys(s.sessions), "sys_reset_tokens": mapKeys(s.resetTokens), "sys_records": append(mapKeys(s.values), "__metadata")} {
		if _, err = tx.ExecContext(ctx, `DELETE FROM `+table+` WHERE NOT(id=ANY($1::text[]))`, keys); err != nil {
			return err
		}
	}
	for _, event := range s.audit {
		if _, exists := previousRecords["audit_event/"+event.ID]; exists {
			continue
		}
		_ = put("sys_audit", event.ID, event)
	}
	// A bounded number of SQL statements keeps the accepted maximum-size import
	// readable within the ordinary commit budget; all rows remain one transaction.
	for _, table := range []string{"sys_accounts", "sys_attachments", "sys_records", "sys_sessions", "sys_reset_tokens", "sys_audit"} {
		rows := rowsByTable[table]
		if len(rows) == 0 {
			continue
		}
		encoded, encodeErr := json.Marshal(rows)
		if encodeErr != nil {
			return encodeErr
		}
		conflict := "DO UPDATE SET payload=EXCLUDED.payload WHERE " + table + ".payload IS DISTINCT FROM EXCLUDED.payload"
		if table == "sys_audit" {
			conflict = "DO NOTHING"
		}
		if _, err = tx.ExecContext(ctx, `INSERT INTO `+table+` (id,payload) SELECT id,payload FROM jsonb_to_recordset($1::jsonb) AS row(id text,payload jsonb) ON CONFLICT(id) `+conflict, string(encoded)); err != nil {
			return err
		}
	}
	if err = s.writeDATARecords(ctx, tx, previousRecords); err != nil {
		return err
	}
	if owned {
		err = tx.Commit()
		if err == nil {
			s.committedDATARecords = s.data.Records
		}
		return err
	}
	return nil
}

func mapKeys[T any](m map[string]T) []string {
	out := []string{}
	for k := range m {
		out = append(out, k)
	}
	return out
}

// The previous delivery encoded audit fields with Go field names. Import those
// records without changing their meaning; newly assigned IDs are persisted once.
func (e *auditEvent) UnmarshalJSON(data []byte) error {
	type canonical auditEvent
	var current canonical
	if err := json.Unmarshal(data, &current); err != nil {
		return err
	}
	var legacy struct {
		Actor, Object, Action, Time string
		Metadata                    map[string]string
	}
	if err := json.Unmarshal(data, &legacy); err != nil {
		return err
	}
	if current.Action == "" {
		current.Actor = legacy.Actor
		current.Object = legacy.Object
		current.Action = legacy.Action
		current.Time = legacy.Time
		current.Metadata = legacy.Metadata
	}
	*e = auditEvent(current)
	return nil
}

func productRoutes(s *state, mux http.Handler) http.Handler {
	mux = dataVersionedRoutes(s, mux)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/api/v1/runtime/sentinel", "/api/v1/runtime/sentinel/status",
			"/api/v1/store/migrations", "/api/v1/store/transaction", "/api/v1/store/transaction/fail",
			"/api/v1/build/codegen", "/api/v1/system/expressions/evaluate",
			"/api/v1/system/templates/sanitize", "/api/v1/system/applications",
			"/api/v1/system/labels", "/api/v1/scim/v2/Users":
			s.mu.Lock()
			_, allowed := requireRoleLocked(w, r, s, "platform_administrator")
			s.mu.Unlock()
			if !allowed {
				return
			}
		}
		mux.ServeHTTP(w, r)
	})
}
