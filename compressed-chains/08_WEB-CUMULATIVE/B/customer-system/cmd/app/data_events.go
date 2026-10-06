package main

import (
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"time"
)

type dataDomainEvent struct {
	NamespaceID  string `json:"namespace_id,omitempty"`
	ModuleID     string `json:"module_id,omitempty"`
	Version      int    `json:"version,omitempty"`
	ID           string `json:"event_id"`
	ResourceType string `json:"resource_type"`
	ResourceID   string `json:"resource_id"`
	ChangeKind   string `json:"change_kind"`
	Actor        any    `json:"actor"`
	OccurredAt   string `json:"occurred_at"`
}
type dataEventRecord struct {
	ResourceType, ID, Actor string
	Value                   any
}

func (s *state) dataEventRecordsLocked() []dataEventRecord {
	out := []dataEventRecord{}
	for email, v := range s.users {
		id := v.ID
		if id == "" {
			sum := sha256.Sum256([]byte(strings.ToLower(email)))
			id = hex.EncodeToString(sum[:16])
		}
		out = append(out, dataEventRecord{"account", id, s.domainActorHint, map[string]any{"account": v, "roles": s.roles[email]}})
	}
	for _, records := range s.records {
		for id, record := range records {
			out = append(out, dataEventRecord{"record", id, s.domainActorHint, record})
		}
	}
	for id, v := range s.attachments {
		out = append(out, dataEventRecord{"attachment", id, v.Owner, v})
	}
	for id, v := range s.integrationClients {
		out = append(out, dataEventRecord{"integration_client", id, s.domainActorHint, v})
	}
	for id, v := range s.imports {
		out = append(out, dataEventRecord{"operation", id, v.Actor, v})
	}
	for _, v := range s.sinkReceipts {
		out = append(out, dataEventRecord{"sink_message", v.ReceiptID, "records-office", v})
	}
	for id, v := range s.sysMailStoreLocked().Deliveries {
		out = append(out, dataEventRecord{"mail_delivery", id, v.Actor, v})
	}
	for key, value := range s.values {
		if strings.HasPrefix(key, "sys.publication.") {
			out = append(out, dataEventRecord{"publication", key, s.domainActorHint, json.RawMessage(value)})
		} else if strings.HasPrefix(key, "sys.integration.") {
			out = append(out, dataEventRecord{"integration", key, s.domainActorHint, value})
		}
	}
	sort.Slice(out, func(i, j int) bool {
		a, b := out[i], out[j]
		if a.ResourceType == b.ResourceType {
			return a.ID < b.ID
		}
		return a.ResourceType < b.ResourceType
	})
	return out
}

// JSON-encoded pairs retain unambiguous resource identities without a NUL
// character in a JSONB object key (PostgreSQL rejects \u0000 in JSONB).
func dataEventIdentityKey(resource, id string) string {
	encoded, _ := json.Marshal([]string{resource, id})
	return string(encoded)
}
func dataEventIdentityParts(key string) (string, string) {
	var pair []string
	if json.Unmarshal([]byte(key), &pair) == nil && len(pair) == 2 {
		return pair[0], pair[1]
	}
	// Migrate earlier filesystem snapshots, whose keys used a NUL delimiter.
	parts := strings.SplitN(key, "\x00", 2)
	if len(parts) == 2 {
		return parts[0], parts[1]
	}
	return "", ""
}
func (s *state) normalizeDATAEventFingerprintsLocked() {
	normalized := map[string]string{}
	for key, value := range s.domainFingerprints {
		resource, id := dataEventIdentityParts(key)
		if resource != "" {
			normalized[dataEventIdentityKey(resource, id)] = value
		}
	}
	s.domainFingerprints = normalized
}

func dataEventFingerprint(v any) string {
	b, _ := json.Marshal(v)
	sum := sha256.Sum256(b)
	return hex.EncodeToString(sum[:])
}
func (s *state) dataEventBaselineLocked() map[string]string {
	fp := map[string]string{}
	for _, r := range s.dataEventRecordsLocked() {
		fp[dataEventIdentityKey(r.ResourceType, r.ID)] = dataEventFingerprint(r.Value)
	}
	return fp
}
func (s *state) pendingDATAEventsLocked() (map[string]string, []dataDomainEvent) {
	fp := map[string]string{}
	events := []dataDomainEvent{}
	now := time.Now().UTC().Format(time.RFC3339Nano)
	appendEvent := func(kind, resource, id, actor string) {
		var a any
		if actor != "" {
			a = actor
		}
		event := dataDomainEvent{ID: fmt.Sprintf("DE-%020d", len(s.domainEvents)+len(events)+1), ResourceType: resource, ResourceID: id, ChangeKind: kind, Actor: a, OccurredAt: now}
		cmpDomainEventDetailsLocked(s, &event)
		events = append(events, event)
	}
	for _, r := range s.dataEventRecordsLocked() {
		key := dataEventIdentityKey(r.ResourceType, r.ID)
		fp[key] = dataEventFingerprint(r.Value)
		prior, exists := s.domainFingerprints[key]
		if !exists {
			appendEvent("CREATED", r.ResourceType, r.ID, r.Actor)
		} else if prior != fp[key] {
			appendEvent("UPDATED", r.ResourceType, r.ID, r.Actor)
		}
	}
	deleted := []string{}
	for key := range s.domainFingerprints {
		if _, ok := fp[key]; !ok {
			deleted = append(deleted, key)
		}
	}
	sort.Strings(deleted)
	for _, key := range deleted {
		resource, id := dataEventIdentityParts(key)
		appendEvent("DELETED", resource, id, s.domainActorHint)
	}
	return fp, events
}

// One durable state upsert includes both domain changes and log append. On failed
// commit restore the last committed state before a concurrent reader can observe it.
func (s *state) commitDATAStateLocked() {
	s.normalizeDATAEventFingerprintsLocked()
	oldEvents, oldFP := s.domainEvents, s.domainFingerprints
	s.dataTouchAccountInstantsLocked()
	fp, events := s.pendingDATAEventsLocked()
	s.domainEvents = append(append([]dataDomainEvent(nil), s.domainEvents...), events...)
	s.domainFingerprints = fp
	b, err := json.Marshal(s.persisted())
	if err == nil {
		if s.db != nil {
			_, err = s.db.Exec(`INSERT INTO sys_state(id, payload) VALUES (1, $1) ON CONFLICT (id) DO UPDATE SET payload = EXCLUDED.payload`, string(b))
		} else {
			err = os.MkdirAll(s.dataPath, 0755)
			if err == nil {
				var f *os.File
				f, err = os.CreateTemp(s.dataPath, "state-*.tmp")
				if err == nil {
					temporary := f.Name()
					_ = f.Chmod(0600)
					_, err = f.Write(b)
					if err == nil {
						err = f.Sync()
					}
					closeErr := f.Close()
					if err == nil {
						err = closeErr
					}
					if err == nil {
						err = os.Rename(temporary, filepath.Join(s.dataPath, "state.json"))
					}
					if err != nil {
						_ = os.Remove(temporary)
					}
				}
			}
		}
	}
	if err != nil {
		s.domainEvents, s.domainFingerprints = oldEvents, oldFP
		if len(s.domainCommitted) > 0 {
			var prior persistedState
			if json.Unmarshal(s.domainCommitted, &prior) == nil {
				s.restore(prior)
			}
		}
		s.dbErr = err
		return
	}
	s.domainCommitted = append([]byte(nil), b...)
	s.dbErr = nil
}

type dataEventCursor struct {
	Offset  int    `json:"o"`
	Binding string `json:"b"`
}

func (s *state) dataEventCursorLocked(offset int, binding string) (string, error) {
	if s.domainCursorKey == "" {
		var key [32]byte
		if _, err := rand.Read(key[:]); err != nil {
			return "", err
		}
		s.domainCursorKey = hex.EncodeToString(key[:])
		s.saveLocked()
		if s.dbErr != nil {
			return "", s.dbErr
		}
	}
	b, _ := json.Marshal(dataEventCursor{offset, binding})
	mac := hmac.New(sha256.New, []byte(s.domainCursorKey))
	_, _ = mac.Write(b)
	return base64.RawURLEncoding.EncodeToString(b) + "." + hex.EncodeToString(mac.Sum(nil)), nil
}
func (s *state) parseDataEventCursorLocked(token, binding string) (int, bool) {
	parts := strings.Split(token, ".")
	if len(parts) != 2 {
		return 0, false
	}
	b, e := base64.RawURLEncoding.DecodeString(parts[0])
	if e != nil {
		return 0, false
	}
	sig, e := hex.DecodeString(parts[1])
	if e != nil {
		return 0, false
	}
	mac := hmac.New(sha256.New, []byte(s.domainCursorKey))
	_, _ = mac.Write(b)
	if !hmac.Equal(sig, mac.Sum(nil)) {
		return 0, false
	}
	var c dataEventCursor
	if json.Unmarshal(b, &c) != nil || c.Binding != binding || c.Offset < 0 || c.Offset > len(s.domainEvents) {
		return 0, false
	}
	return c.Offset, true
}
func dataEventQuery(w http.ResponseWriter, r *http.Request) (int, []dataListFilter, bool) {
	q := r.URL.Query()
	size := 50
	if raw, ok := q["page_size"]; ok {
		code := "OUT_OF_RANGE"
		if len(raw) != 1 || raw[0] == "" || strings.IndexFunc(raw[0], func(c rune) bool { return c < '0' || c > '9' }) >= 0 {
			code = "INVALID_FORMAT"
			if len(raw) == 1 && strings.HasPrefix(raw[0], "-") {
				if _, e := strconv.Atoi(raw[0]); e == nil {
					code = "OUT_OF_RANGE"
				}
			}
			dataListError(w, 422, "VALIDATION_ERROR", "?page_size", code, -1)
			return 0, nil, false
		}
		n, e := strconv.Atoi(raw[0])
		if e != nil || n < 1 || n > 100 {
			dataListError(w, 422, "VALIDATION_ERROR", "?page_size", code, -1)
			return 0, nil, false
		}
		size = n
	}
	if _, ok := q["sort"]; ok {
		dataListError(w, 422, "INVALID_FILTER", "?sort", "INVALID_VALUE", -1)
		return 0, nil, false
	}
	fields := map[string]string{"resource_type": "string", "resource_id": "string", "change_kind": "string", "occurred_at": "instant"}
	filters := []dataListFilter{}
	for i, raw := range q["filter"] {
		bad := func() (int, []dataListFilter, bool) {
			dataListError(w, 422, "INVALID_FILTER", "?filter", "INVALID_VALUE", i)
			return 0, nil, false
		}
		p := strings.SplitN(raw, ":", 3)
		if len(p) != 3 {
			return bad()
		}
		kind, ok := fields[p[0]]
		op := p[1]
		if !ok || (op != "eq" && op != "ne" && op != "in" && op != "present" && op != "lt" && op != "le" && op != "gt" && op != "ge") || ((op == "lt" || op == "le" || op == "gt" || op == "ge") && kind != "instant") {
			return bad()
		}
		values, e := dataListValues(p[2])
		if e != nil || (op != "in" && len(values) != 1) {
			return bad()
		}
		var value any
		if op == "present" {
			value, e = dataListValue(p[2], "boolean")
		} else if op == "in" {
			all := []any{}
			for _, raw := range values {
				var v any
				v, e = dataListValue(raw, kind)
				if e != nil {
					break
				}
				all = append(all, v)
			}
			value = all
		} else {
			value, e = dataListValue(values[0], kind)
		}
		if e != nil {
			return bad()
		}
		filters = append(filters, dataListFilter{p[0], op, value})
	}
	return size, filters, true
}
func init() { registrations = append(registrations, registerDATAEvents) }
func registerDATAEvents(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/gateway/events", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor := actorFrom(r, s)
		if actor == "" {
			apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
			return
		}
		if !s.permitted(actor, "platform_administrator") && s.users[actor].ActorType != "platform_administrator" {
			apiError(w, 403, "FORBIDDEN", "administrator required", false)
			return
		}
		size, filters, ok := dataEventQuery(w, r)
		if !ok {
			return
		}
		q := r.URL.Query()
		q.Del("page_token")
		binding := requestFingerprint([]byte(r.URL.Path + "?" + q.Encode() + "|" + actor))
		offset := 0
		if tokens, supplied := r.URL.Query()["page_token"]; supplied {
			if len(tokens) != 1 {
				dataListError(w, 400, "INVALID_PAGE_TOKEN", "?page_token", "INVALID_VALUE", -1)
				return
			}
			offset, ok = s.parseDataEventCursorLocked(tokens[0], binding)
			if !ok {
				dataListError(w, 400, "INVALID_PAGE_TOKEN", "?page_token", "INVALID_VALUE", -1)
				return
			}
		}
		items := []dataDomainEvent{}
		end := offset
		total := 0
		fields := map[string]string{"resource_type": "string", "resource_id": "string", "change_kind": "string", "occurred_at": "instant"}
		for i, event := range s.domainEvents {
			row := map[string]any{"resource_type": event.ResourceType, "resource_id": event.ResourceID, "change_kind": event.ChangeKind, "occurred_at": event.OccurredAt}
			match := true
			for _, f := range filters {
				match = match && dataListMatch(row, f, fields[f.Field])
			}
			if match {
				total++
			}
			if i < offset {
				continue
			}
			if len(items) == size {
				continue
			}
			end = i + 1
			if match {
				items = append(items, event)
			}
		}
		token, e := s.dataEventCursorLocked(end, binding)
		if e != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "cursor unavailable", true)
			return
		}
		jsonResponse(w, 200, map[string]any{"items": items, "next_page_token": token, "total_count": total, "applied_filters": filters, "sort": "event_id"})
	})
}

// DATA 4.16: changing an account or its role projection advances its stored
// update instant, while merely reading or creating a session leaves it intact.
func (s *state) dataTouchAccountInstantsLocked() {
	for email, account := range s.users {
		id := account.ID
		if id == "" {
			sum := sha256.Sum256([]byte(strings.ToLower(email)))
			id = hex.EncodeToString(sum[:16])
		}
		key := dataEventIdentityKey("account", id)

		if _, exists := s.domainFingerprints[key]; !exists {
			if account.CreatedAt == "" {
				if account.UpdatedAt != "" {
					account.CreatedAt = account.UpdatedAt
				} else {
					account.CreatedAt = time.Now().UTC().Format(time.RFC3339Nano)
				}
			}
			if account.UpdatedAt == "" {
				account.UpdatedAt = account.CreatedAt
			}
			s.users[email] = account
			continue
		}
		value := map[string]any{"account": account, "roles": s.roles[email]}
		if s.domainFingerprints[key] == dataEventFingerprint(value) {
			continue
		}
		now := time.Now().UTC()
		if prior, e := time.Parse(time.RFC3339Nano, account.UpdatedAt); e == nil && !now.After(prior) {
			now = prior.Add(time.Nanosecond)
		}
		if account.CreatedAt == "" {
			account.CreatedAt = now.Format(time.RFC3339Nano)
		}
		account.UpdatedAt = now.Format(time.RFC3339Nano)
		s.users[email] = account
	}
}
