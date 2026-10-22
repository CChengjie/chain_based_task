package main

import (
	"context"
	"encoding/json"
	"time"
)

// Serialize all process writers, including image CLI invocations, on PostgreSQL.
// The generation check refreshes compatibility projections after another writer
// commits. No HTTP listener or in-process cache is required by the CLI.
func (s *state) databaseLease(refresh bool) (func(), error) {
	if s.db == nil {
		return func() {}, nil
	}
	ctx, cancel := s.operationContext()
	defer cancel()
	conn, e := s.db.Conn(ctx)
	if e != nil {
		return nil, e
	}
	if _, e = conn.ExecContext(ctx, `SELECT pg_advisory_lock(31120265)`); e != nil {
		conn.Close()
		return nil, e
	}
	release := func() {
		ctx, cancel := context.WithTimeout(context.Background(), time.Second)
		defer cancel()
		_, _ = conn.ExecContext(ctx, `SELECT pg_advisory_unlock(31120265)`)
		_ = conn.Close()
	}
	if refresh {
		var generation *string
		e = conn.QueryRowContext(ctx, `SELECT payload->'data'->>'generation' FROM sys_records WHERE id='__metadata'`).Scan(&generation)
		if e == nil && generation != nil && *generation != s.data.Generation {
			s.mu.Lock()
			before, _ := json.Marshal(s.snapshot())
			s.mu.Unlock()
			e = s.loadDatabase()
			if e != nil {
				s.mu.Lock()
				var old persistedState
				_ = json.Unmarshal(before, &old)
				s.restore(old)
				s.mu.Unlock()
			}
		}
		if e != nil {
			release()
			return nil, e
		}
	}
	return release, nil
}
