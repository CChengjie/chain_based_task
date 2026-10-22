package main

import (
	"bytes"
	"c311-ref-stage/migrations"
	"context"
	"database/sql"
	"encoding/json"
	"errors"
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
	return context.WithTimeout(ctx, 3*time.Second)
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
		release, leaseErr := s.databaseLease(true)
		if leaseErr != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		defer release()
		s.mu.Lock()
		if s.db != nil && !s.ready {
			s.mu.Unlock()
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
			return
		}
		previous, _ := json.Marshal(s.snapshot())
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
		if err == nil && s.db != nil {
			ctx, cancel := s.operationContext()
			s.tx, err = s.db.BeginTx(ctx, nil)
			if err == nil {
				err = s.persistLocked()
				if err == nil {
					err = s.tx.Commit()
				} else {
					_ = s.tx.Rollback()
				}
				s.tx = nil
			}
			cancel()
		}
		s.requestActive = false

		if err != nil {
			var old persistedState
			_ = json.Unmarshal(previous, &old)
			s.restore(old)
			s.dbErr = err
		}
		s.requestID = ""
		s.currentActor = ""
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

func initializeDatabase(s *state) {
	for {
		ctx, cancel := s.operationContext()
		release, err := s.databaseLease(false)
		if err == nil {
			err = migrateSYS(ctx, s)
			release()
		}
		cancel()
		s.mu.Lock()
		s.dbErr = err
		if err == nil {
			s.ready = true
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
func (s *state) loadDatabase() error {
	s.mu.Lock()
	defer s.mu.Unlock()
	ctx, cancel := s.operationContext()
	defer cancel()
	var data []byte
	err := s.db.QueryRowContext(ctx, `SELECT payload FROM sys_records WHERE id='__metadata'`).Scan(&data)
	if errors.Is(err, sql.ErrNoRows) {
		err = s.db.QueryRowContext(ctx, `SELECT payload FROM sys_state WHERE id=1`).Scan(&data)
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
		if e := s.db.QueryRowContext(ctx, `SELECT EXISTS(SELECT 1 FROM sys_records WHERE id='__metadata')`).Scan(&exists); e != nil {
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
				rows, e := s.db.QueryContext(ctx, `SELECT id,payload,created_at FROM `+table+` ORDER BY id`)
				if e != nil {
					return e
				}
				for rows.Next() {
					var id string
					var b []byte
					var created time.Time
					if e = rows.Scan(&id, &b, &created); e != nil {
						rows.Close()
						return e
					}
					if s.legacyCreated == nil {
						s.legacyCreated = map[string]string{}
					}
					model := "integration"
					if strings.HasPrefix(id, "content/") {
						model = "publication"
					}
					if strings.HasPrefix(id, "mail/") && id != "mail/credential" {
						model = "mail_delivery"
					}
					if table == "sys_records" {
						s.legacyCreated[model+"/"+id] = created.UTC().Format(time.RFC3339Nano)
					}
					if table == "sys_attachments" {
						s.legacyCreated["attachment/"+id] = created.UTC().Format(time.RFC3339Nano)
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
	return s.persistLocked()
}

func (s *state) persistLocked() error {
	if s.db != nil || s.data.Records != nil {
		s.syncDataLocked()
	}
	projection := s.snapshot()
	projection.Data.Generation = ""
	s.data.Generation = digest(projection)
	data, err := json.Marshal(s.snapshot())
	if err != nil {
		return err
	}
	if s.db == nil {
		if s.dataPath == "" {
			return nil
		}
		if err = os.MkdirAll(s.dataPath, 0700); err != nil {
			return err
		}
		return os.WriteFile(filepath.Join(s.dataPath, "state.json"), data, 0600)
	}
	ctx, cancel := s.operationContext()
	defer cancel()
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
	put := func(table, id string, v any) error {
		b, e := json.Marshal(v)
		if e != nil {
			return e
		}
		_, e = tx.ExecContext(ctx, `INSERT INTO `+table+` (id,payload) VALUES($1,$2) ON CONFLICT(id) DO UPDATE SET payload=EXCLUDED.payload WHERE `+table+`.payload IS DISTINCT FROM EXCLUDED.payload`, id, string(b))
		return e
	}
	metadata := persistedState{Data: s.data, Roles: s.roles, Queues: s.queues, Reminders: s.reminders, Revision: s.revision}
	if err = put("sys_records", "__metadata", metadata); err != nil {
		return err
	}

	accountRows := []object{}
	for id, v := range s.users {
		accountRows = append(accountRows, object{"id": id, "payload": v})
	}
	accountBytes, _ := json.Marshal(accountRows)
	if _, err = tx.ExecContext(ctx, `INSERT INTO sys_accounts(id,payload) SELECT id,payload FROM jsonb_to_recordset($1::jsonb) AS x(id text,payload jsonb) ON CONFLICT(id) DO UPDATE SET payload=EXCLUDED.payload WHERE sys_accounts.payload IS DISTINCT FROM EXCLUDED.payload`, string(accountBytes)); err != nil {
		return err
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
	for _, v := range s.audit {
		b, e := json.Marshal(v)
		if e != nil {
			return e
		}
		if _, e = tx.ExecContext(ctx, `INSERT INTO sys_audit(id,payload) VALUES($1,$2) ON CONFLICT(id) DO NOTHING`, v.ID, string(b)); e != nil {
			return e
		}
	}
	if err = s.persistModels(ctx, tx); err != nil {
		return err
	}
	if owned {
		return tx.Commit()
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

func productRoutes(s *state, mux *http.ServeMux) http.Handler {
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
		if !handleSYSContent(w, r, s) {
			mux.ServeHTTP(w, r)
		}
	})
}
