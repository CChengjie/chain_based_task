package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strconv"
	"strings"
	"sync"
	"time"
)

type autActionOutcome struct {
	Position         int     `json:"position"`
	Kind             string  `json:"kind"`
	Outcome          string  `json:"outcome"`
	Attempts         int     `json:"attempts"`
	Reason           *string `json:"reason"`
	StatusCode       *int    `json:"status_code"`
	TokenAcquisition *string `json:"token_acquisition"`
	DeliveryID       *string `json:"delivery_id,omitempty"`
}
type autDomainEvent struct {
	ID         string         `json:"id"`
	EventType  string         `json:"event_type"`
	Namespace  string         `json:"namespace"`
	Module     string         `json:"module"`
	ResourceID string         `json:"resource_id"`
	Actor      string         `json:"actor"`
	OccurredAt string         `json:"occurred_at"`
	Values     map[string]any `json:"values"`
	CreatedBy  string         `json:"created_by"`
}

func autScheduleError(trigger autTrigger) string {
	if trigger.EventType != "schedule.due" {
		return ""
	}
	schedule := trigger.Schedule
	if schedule == nil {
		return "/trigger/schedule"
	}
	at, hasAt := schedule["at"]
	every, hasEvery := schedule["every_seconds"]
	if hasAt == hasEvery {
		return "/trigger/schedule"
	}
	if hasAt {
		raw, ok := at.(string)
		if !ok {
			return "/trigger/schedule/at"
		}
		if _, err := time.Parse(time.RFC3339Nano, raw); err != nil {
			return "/trigger/schedule/at"
		}
		if len(schedule) != 1 {
			return "/trigger/schedule"
		}
		return ""
	}
	seconds, ok := every.(float64)
	if !ok || seconds < 60 || seconds != float64(int64(seconds)) || seconds > 3155760000 {
		return "/trigger/schedule/every_seconds"
	}
	if anchor, exists := schedule["starts_at"]; exists {
		raw, ok := anchor.(string)
		if !ok {
			return "/trigger/schedule/starts_at"
		}
		if _, err := time.Parse(time.RFC3339Nano, raw); err != nil {
			return "/trigger/schedule/starts_at"
		}
	}
	for key := range schedule {
		if key != "every_seconds" && key != "starts_at" {
			return "/trigger/schedule/" + key
		}
	}
	return ""
}

// Selected definitions and next-due cursors share the product's durable state.
func autSelectLocked(s *state, item autWorkflow) {
	data, _ := json.Marshal(item)
	s.values["aut.selected."+item.ID] = string(data)
	s.values["aut.anchor."+item.ID] = autNow().UTC().Format(time.RFC3339Nano)
	delete(s.values, "aut.next."+item.ID)
}
func autSelectedLocked(s *state, current autWorkflow) (autWorkflow, bool) {
	if !current.Active || current.ActiveVersion == nil || !current.Trigger.Enabled {
		return autWorkflow{}, false
	}
	var selected autWorkflow
	if json.Unmarshal([]byte(s.values["aut.selected."+current.ID]), &selected) != nil || selected.Version != *current.ActiveVersion {
		return autWorkflow{}, false
	}
	selected.Trigger.Enabled = current.Trigger.Enabled
	return selected, true
}
func autWorker(s *state) {
	seconds, _ := strconv.Atoi(os.Getenv("SCHEDULER_TICK_SECONDS"))
	if seconds < 1 {
		seconds = 1
	}
	ticker := time.NewTicker(time.Duration(seconds) * time.Second)
	defer ticker.Stop()
	for {
		select {
		case <-s.stop:
			return
		case <-ticker.C:
			s.mu.Lock()
			ready := s.ready && s.dbErr == nil
			s.mu.Unlock()
			if !ready {
				continue
			}
			autRecoverInterrupted(s)
			autEvaluateScheduled(s, autNow())
			autProcessDomainEvents(s)
		}
	}
}
func autRecoverInterrupted(s *state) {
	s.mu.Lock()
	defer s.mu.Unlock()
	changed := false
	for i, e := range s.executions {
		if e.Result == nil {
			result, reason, ended := "FAILED", "INTERRUPTED", autNow().UTC().Format(time.RFC3339Nano)
			e.Result, e.Error, e.EndedAt = &result, &reason, &ended
			for j, action := range e.Actions {
				if action.Outcome == "" {
					action.Outcome = "FAILED"
					action.Reason = &reason
					e.Actions[j] = action
				}
			}
			s.executions[i] = e
			changed = true
		}
	}
	if changed {
		s.saveLocked()
	}
}

func autEvaluateScheduled(s *state, now time.Time) {
	type pending struct {
		workflow autWorkflow
		due      time.Time
		claim    string
	}
	jobs := []pending{}
	s.mu.Lock()
	for _, current := range s.workflows {
		item, ok := autSelectedLocked(s, current)
		if !ok || item.Trigger.EventType != "schedule.due" || autScheduleError(item.Trigger) != "" {
			continue
		}
		var due time.Time
		schedule := item.Trigger.Schedule
		if at, ok := schedule["at"].(string); ok {
			due, _ = time.Parse(time.RFC3339Nano, at)
		} else {
			anchorRaw := s.values["aut.anchor."+item.ID]
			if explicit, ok := schedule["starts_at"].(string); ok {
				anchorRaw = explicit
			}
			anchor, err := time.Parse(time.RFC3339Nano, anchorRaw)
			if err != nil {
				continue
			}
			interval := time.Duration(schedule["every_seconds"].(float64)) * time.Second
			due = anchor.Add(interval)
			if stored := s.values["aut.next."+item.ID]; stored != "" {
				if next, err := time.Parse(time.RFC3339Nano, stored); err == nil {
					due = next
				}
			}
			if due.After(now) {
				continue
			}
			// Coalesce missed occurrences and advance to the first occurrence after now.
			count := now.Sub(anchor)/interval + 1
			s.values["aut.next."+item.ID] = anchor.Add(count * interval).UTC().Format(time.RFC3339Nano)
		}
		if due.After(now) {
			continue
		}
		claim := fmt.Sprintf("aut.claim.schedule.%s.%d.%s", item.ID, item.Version, due.UTC().Format(time.RFC3339Nano))
		if _, seen := s.values[claim]; seen {
			continue
		}
		s.values[claim] = "CLAIMED"
		jobs = append(jobs, pending{item, due, claim})
	}
	if len(jobs) > 0 {
		s.saveLocked()
		if s.dbErr != nil {
			jobs = nil
		}
	}
	s.mu.Unlock()
	for _, job := range jobs {
		ctx := map[string]any{"now": now, "event.occurred_at": job.due}
		autExecute(s, job.workflow, ctx, nil, nil)
	}
}

// Called before the source transaction is saved. The worker reads this durable
// outbox only after the source lock/transaction has committed.
func autQueueDomainEventLocked(s *state, m cmpModule, record cmpRecord, kind, actor string) {
	id, err := newSessionToken()
	if err != nil {
		return
	}
	snapshot := map[string]any{}
	for key, value := range record.Values {
		snapshot[key] = value
	}
	event := autDomainEvent{ID: id, EventType: "record." + strings.ToLower(kind), Namespace: s.namespaces[m.NamespaceID].Slug, Module: m.Handle, ResourceID: record.ID, Actor: actor, OccurredAt: autNow().UTC().Format(time.RFC3339Nano), Values: snapshot, CreatedBy: record.CreatedBy}
	data, _ := json.Marshal(event)
	s.values["aut.event."+id] = string(data)
}
func autRunAsLocked(s *state, identity string) (string, bool) {
	for email, account := range s.users {
		if email == identity || account.ID == identity {
			return email, account.Active && strings.EqualFold(account.ActorType, "staff")
		}
	}
	return "", false
}
func autReadScopeLocked(s *state, identity string, event autDomainEvent) bool {
	actor, active := autRunAsLocked(s, identity)
	if !active {
		return false
	}
	if event.Namespace != "" || event.Module != "" {
		found := false
		for _, module := range s.modules {
			if module.Handle == event.Module && s.namespaces[module.NamespaceID].Slug == event.Namespace {
				snapshot := cmpRecord{ID: event.ResourceID, ModuleID: module.ID, NamespaceID: module.NamespaceID, Values: event.Values, CreatedBy: event.CreatedBy}
				if !cmpPermissionAllowedLocked(s, actor, module, "read", &snapshot) {
					return false
				}
				found = true
				break
			}
		}
		if !found {
			return false
		}
	}
	if s.roles[actor]["platform_administrator"] {
		return true
	}
	account := s.users[actor]
	for key, memberships := range map[string][]string{"department_code": account.DepartmentCodes, "district_code": account.DistrictCodes} {
		if value, ok := event.Values[key].(string); ok && value != "" {
			found := false
			for _, code := range memberships {
				found = found || code == value
			}
			if !found {
				return false
			}
		}
	}
	return true
}
func autProcessDomainEvents(s *state) {
	type pending struct {
		workflow autWorkflow
		event    autDomainEvent
	}
	jobs := []pending{}
	s.mu.Lock()
	for key, raw := range s.values {
		if !strings.HasPrefix(key, "aut.event.") {
			continue
		}
		var event autDomainEvent
		if json.Unmarshal([]byte(raw), &event) != nil {
			continue
		}
		for _, current := range s.workflows {
			item, ok := autSelectedLocked(s, current)
			if !ok || item.Trigger.EventType != event.EventType || item.Trigger.Namespace != event.Namespace || item.Trigger.Module != event.Module {
				continue
			}
			claim := "aut.claim.event." + event.ID + "." + item.Trigger.ID
			if _, seen := s.values[claim]; seen {
				continue
			}
			s.values[claim] = "DENIED"
			if autReadScopeLocked(s, item.RunAs, event) {
				s.values[claim] = "CLAIMED"
				jobs = append(jobs, pending{item, event})
			}
		}
		// Each event is checked against the active triggers once, including denials.
		delete(s.values, key)
	}
	s.saveLocked()
	if s.dbErr != nil {
		jobs = nil
	}
	s.mu.Unlock()
	for _, job := range jobs {
		instant, _ := time.Parse(time.RFC3339Nano, job.event.OccurredAt)
		ctx := map[string]any{"now": autNow(), "event.occurred_at": instant, "event.resource_type": job.event.Module, "event.resource_id": job.event.ResourceID, "event.actor": job.event.Actor, "event.change_kind": strings.ToUpper(strings.TrimPrefix(job.event.EventType, "record."))}
		for key, value := range job.event.Values {
			ctx["record."+key] = value
		}
		resourceType, resourceID := job.event.Module, job.event.ResourceID
		autExecute(s, job.workflow, ctx, &resourceType, &resourceID)
	}
}

func autExecute(s *state, item autWorkflow, ctx map[string]any, resourceType, resourceID *string) {
	id, err := newSessionToken()
	if err != nil {
		return
	}
	e := autExecution{ID: id, WorkflowID: item.ID, WorkflowVersion: item.Version, TriggerID: item.Trigger.ID, EventType: item.Trigger.EventType, ResourceType: resourceType, ResourceID: resourceID, Conditions: []map[string]any{}, Actions: []autActionOutcome{}, StartedAt: autNow().UTC().Format(time.RFC3339Nano)}
	all := true
	for i, c := range item.Conditions {
		holds, reason := autCondition(c, ctx)
		entry := map[string]any{"position": i, "holds": holds, "reason": nil}
		if reason != "" {
			entry["reason"] = reason
		}
		e.Conditions = append(e.Conditions, entry)
		all = all && holds
	}
	s.mu.Lock()
	s.executions = append(s.executions, e)
	s.saveLocked()
	s.mu.Unlock()
	result := "SKIPPED"
	if all {
		result = "SUCCEEDED"
		for i, action := range item.Actions {
			kind, _ := action["kind"].(string)
			pending := autActionOutcome{Position: i, Kind: kind, Attempts: 1}
			if kind == "HTTP_CALL" {
				pending.Attempts = 0
			}
			e.Actions = append(e.Actions, pending)
			autSaveExecution(s, e)
			outcome := autPerformAction(s, item, e.ID, i, action, ctx)
			e.Actions[i] = outcome
			autSaveExecution(s, e)
			if outcome.Outcome != "SUCCEEDED" {
				result = "FAILED"
				e.Error = outcome.Reason
				break
			}
		}
	}
	ended := autNow().UTC().Format(time.RFC3339Nano)
	e.EndedAt, e.Result = &ended, &result
	s.mu.Lock()
	for i, stored := range s.executions {
		if stored.ID == e.ID {
			s.executions[i] = e
			break
		}
	}
	s.saveLocked()
	s.mu.Unlock()
}
func autPerformAction(s *state, item autWorkflow, executionID string, position int, action map[string]any, ctx map[string]any) autActionOutcome {
	kind, _ := action["kind"].(string)
	out := autActionOutcome{Position: position, Kind: kind, Outcome: "FAILED", Attempts: 1}
	failure := func(reason string) autActionOutcome { out.Reason = &reason; return out }
	s.mu.Lock()
	_, active := autRunAsLocked(s, item.RunAs)
	s.mu.Unlock()
	if !active {
		return failure("RUN_AS_UNAVAILABLE")
	}
	switch kind {
	case "HTTP_CALL":
		return autHTTPAction(s, item, executionID, position, action, ctx)
	case "CREATE_RECORD", "SET_FIELD", "ASSIGN":
		return autRecordAction(s, item, executionID, position, action, ctx)
	case "SEND_MAIL":
		recipients, ok := action["to"].([]any)
		if !ok || len(recipients) < 1 || len(recipients) > 10 {
			return failure("INVALID_VALUE")
		}
		subject, reason := autExpression(action["subject"], ctx)
		if reason != "" {
			return failure(reason)
		}
		body, reason := autExpression(action["body"], ctx)
		if reason != "" {
			return failure(reason)
		}
		title, ok := subject.(string)
		text, ok2 := body.(string)
		if !ok || !ok2 {
			return failure("TYPE_MISMATCH")
		}
		addresses := make([]string, 0, len(recipients))
		for _, raw := range recipients {
			to, reason := autExpression(raw, ctx)
			if reason != "" {
				return failure(reason)
			}
			address, ok := to.(string)
			if !ok {
				return failure("TYPE_MISMATCH")
			}
			addresses = append(addresses, address)
		}
		deliveryID, reason := autEnqueueMail(s, item.RunAs, executionID, position, addresses, title, text)
		if reason != "" {
			return failure(reason)
		}
		out.DeliveryID = &deliveryID
		out.Outcome = "SUCCEEDED"
		return out
	default:
		return failure("UNSUPPORTED_ACTION")
	}
}

func autHTTPAction(s *state, item autWorkflow, executionID string, position int, action map[string]any, ctx map[string]any) autActionOutcome {
	out := autActionOutcome{Position: position, Kind: "HTTP_CALL", Outcome: "FAILED", Attempts: 0}
	fail := func(reason string) autActionOutcome { out.Reason = &reason; return out }
	path, ok := action["path"].(string)
	if !ok || !autHTTPPathValid(path) {
		return fail("INVALID_VALUE")
	}
	rawBody, ok := action["body"].(map[string]any)
	if !ok {
		return fail("INVALID_VALUE")
	}
	payload := map[string]any{}
	for key, expr := range rawBody {
		value, reason := autExpression(expr, ctx)
		if reason != "" {
			return fail(reason)
		}
		if instant, ok := value.(time.Time); ok {
			value = instant.UTC().Format(time.RFC3339Nano)
		}
		payload[key] = value
	}
	digest := sha256.Sum256([]byte(executionID + ":" + strconv.Itoa(position)))
	requestID := hex.EncodeToString(digest[:])
	encoded, _ := json.Marshal(map[string]any{"action": item.Handle, "request_id": requestID, "payload": payload})
	client := &http.Client{Timeout: 5 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	tokenExpiry := time.Now().Add(30 * time.Second)
	retries := 0
	retryConnection := func() bool {
		if retries >= 2 {
			return false
		}
		delay := time.Second
		if retries == 1 {
			delay = 5 * time.Second
		}
		retries++
		time.Sleep(delay)
		return true
	}
	acquire := func() (string, bool) {
		form := url.Values{"grant_type": {"client_credentials"}, "scope": {"workflow.execute"}, "client_id": {os.Getenv("WORKFLOW_CLIENT_ID")}, "client_secret": {os.Getenv("WORKFLOW_CLIENT_SECRET")}}
		req, err := http.NewRequest("POST", os.Getenv("WORKFLOW_OAUTH_TOKEN_URL"), strings.NewReader(form.Encode()))
		if err != nil {
			return "", false
		}
		req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
		var response *http.Response
		for {
			response, err = client.Do(req)
			if err == nil {
				break
			}
			// Token requests consume the same action retry budget as transport
			// failures to the target, but never count as target POST attempts.
			if !retryConnection() {
				return "", false
			}
			req, err = http.NewRequest("POST", os.Getenv("WORKFLOW_OAUTH_TOKEN_URL"), strings.NewReader(form.Encode()))
			if err != nil {
				return "", false
			}
			req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
		}
		defer response.Body.Close()
		var token struct {
			AccessToken string          `json:"access_token"`
			ExpiresIn   json.RawMessage `json:"expires_in"`
		}
		if response.StatusCode < 200 || response.StatusCode >= 300 || json.NewDecoder(io.LimitReader(response.Body, 1<<20)).Decode(&token) != nil || token.AccessToken == "" {
			return "", false
		}
		var seconds float64
		if json.Unmarshal(token.ExpiresIn, &seconds) != nil {
			var text string
			if json.Unmarshal(token.ExpiresIn, &text) == nil {
				seconds, _ = strconv.ParseFloat(text, 64)
			}
		}
		if seconds > 0 {
			tokenExpiry = time.Now().Add(time.Duration(seconds * float64(time.Second)))
		}
		return token.AccessToken, true
	}
	cacheKey := os.Getenv("WORKFLOW_OAUTH_TOKEN_URL") + "|" + os.Getenv("WORKFLOW_CLIENT_ID") + "|" + os.Getenv("WORKFLOW_CLIENT_SECRET")
	autTokenMutex.Lock()
	cached := autTokenCaches[s]
	autTokenMutex.Unlock()
	token := cached.token
	acquisition := "REUSED"
	if cached.key != cacheKey || token == "" || !time.Now().Before(cached.expires) {
		var success bool
		token, success = acquire()
		acquisition = "ACQUIRED"
		if !success {
			acquisition = "FAILED"
			out.TokenAcquisition = &acquisition
			return fail("TOKEN_ACQUISITION_FAILED")
		}
		autTokenMutex.Lock()
		autTokenCaches[s] = autCachedToken{token: token, key: cacheKey, expires: tokenExpiry}
		autTokenMutex.Unlock()
	}
	out.TokenAcquisition = &acquisition
	refreshed := false
	for {
		req, err := http.NewRequest("POST", strings.TrimRight(os.Getenv("WORKFLOW_API_BASE_URL"), "/")+path, bytes.NewReader(encoded))
		if err != nil {
			return fail("INVALID_VALUE")
		}
		req.Header.Set("Authorization", "Bearer "+token)
		req.Header.Set("Idempotency-Key", requestID)
		if runID := os.Getenv("BENCHMARK_RUN_ID"); runID != "" {
			req.Header.Set("X-Benchmark-Run-Id", runID)
		}
		req.Header.Set("Content-Type", "application/json")
		out.Attempts++
		autActionProgress(s, executionID, position, out)
		response, err := client.Do(req)
		retry := err != nil
		code := "CONNECTION_FAILED"
		if err == nil {
			status := response.StatusCode
			out.StatusCode = &status
			var envelope struct {
				Error string `json:"error"`
			}
			json.NewDecoder(io.LimitReader(response.Body, 1<<20)).Decode(&envelope)
			response.Body.Close()
			code = envelope.Error
			if status >= 200 && status < 300 {
				out.Outcome = "SUCCEEDED"
				return out
			}
			if status == 401 && code == "INVALID_TOKEN" && !refreshed {
				refreshed = true
				var success bool
				token, success = acquire()
				acquisition = "ACQUIRED"
				if !success {
					acquisition = "FAILED"
					return fail("TOKEN_ACQUISITION_FAILED")
				}
				autTokenMutex.Lock()
				autTokenCaches[s] = autCachedToken{token: token, key: cacheKey, expires: tokenExpiry}
				autTokenMutex.Unlock()
				continue
			}
			retry = status == 503 && code == "TEMPORARILY_UNAVAILABLE"
		}
		if !retry || retries >= 2 {
			if code == "" {
				code = "HTTP_REJECTED"
			}
			switch code {
			case "INVALID_CLIENT", "INVALID_TOKEN", "INSUFFICIENT_SCOPE", "TEMPORARILY_UNAVAILABLE", "CONNECTION_FAILED":
			default:
				code = "HTTP_REJECTED"
			}
			return fail(code)
		}
		delay := time.Second
		if retries == 1 {
			delay = 5 * time.Second
		}
		retries++
		time.Sleep(delay)
	}
}

func autRecordAction(s *state, item autWorkflow, executionID string, position int, action map[string]any, ctx map[string]any) autActionOutcome {
	kind, _ := action["kind"].(string)
	out := autActionOutcome{Position: position, Kind: kind, Outcome: "FAILED", Attempts: 1}
	fail := func(reason string) autActionOutcome { out.Reason = &reason; return out }
	values := map[string]any{}
	if kind == "CREATE_RECORD" {
		raw, ok := action["values"].(map[string]any)
		if !ok {
			return fail("INVALID_VALUE")
		}
		for field, expr := range raw {
			v, reason := autExpression(expr, ctx)
			if reason != "" {
				return fail(reason)
			}
			if instant, ok := v.(time.Time); ok {
				v = instant.UTC().Format(time.RFC3339Nano)
			}
			values[field] = v
		}
	} else {
		field, ok := action["field"].(string)
		if !ok {
			return fail("INVALID_VALUE")
		}
		v, reason := autExpression(action["value"], ctx)
		if reason != "" {
			return fail(reason)
		}
		if instant, ok := v.(time.Time); ok {
			v = instant.UTC().Format(time.RFC3339Nano)
		}
		values[field] = v
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	actor, active := autRunAsLocked(s, item.RunAs)
	if !active {
		return fail("RUN_AS_UNAVAILABLE")
	}
	namespace, module := item.Trigger.Namespace, item.Trigger.Module
	if kind == "CREATE_RECORD" {
		namespace, _ = action["namespace"].(string)
		module, _ = action["module"].(string)
	}
	var target cmpModule
	found := false
	for _, m := range s.modules {
		if m.Handle == module && s.namespaces[m.NamespaceID].Slug == namespace {
			target = m
			found = true
			break
		}
	}
	if !found {
		return fail("NOT_FOUND")
	}
	if kind == "CREATE_RECORD" {
		candidate := cmpRecord{Values: values, CreatedBy: actor}
		if !cmpPermissionAllowedLocked(s, actor, target, "create", &candidate) || !autReadScopeLocked(s, item.RunAs, autDomainEvent{Values: values}) {
			return fail("FORBIDDEN")
		}
		if len(cmpFieldErrors(target, values, nil)) > 0 {
			return fail("VALIDATION_ERROR")
		}
		digest := sha256.Sum256([]byte(executionID + ":" + strconv.Itoa(position)))
		id := hex.EncodeToString(digest[:16])
		now := autNow().UTC().Format(time.RFC3339Nano)
		rec := cmpRecord{ID: id, NamespaceID: target.NamespaceID, ModuleID: target.ID, Values: values, Version: 1, CreatedAt: now, UpdatedAt: now, CreatedBy: actor, UpdatedBy: actor}
		if s.records[target.ID] == nil {
			s.records[target.ID] = map[string]cmpRecord{}
		}
		// A replay of this action cannot create another logical record.
		if _, exists := s.records[target.ID][id]; !exists {
			s.records[target.ID][id] = rec
			s.revisions[id] = []cmpRevision{{Version: 1, ChangeKind: "CREATED", ChangedBy: actor, ChangedAt: now, Changes: cmpChanges(nil, values)}}
			autQueueDomainEventLocked(s, target, rec, "CREATED", actor)
			s.recordLocked(actor, id, "record.created", nil)
		}
	} else {
		id, _ := ctx["event.resource_id"].(string)
		rec, exists := s.records[target.ID][id]
		if !exists {
			return fail("NOT_FOUND")
		}
		if !cmpPermissionAllowedLocked(s, actor, target, "update", &rec) || !autReadScopeLocked(s, item.RunAs, autDomainEvent{Namespace: s.namespaces[target.NamespaceID].Slug, Module: target.Handle, ResourceID: rec.ID, Values: rec.Values, CreatedBy: rec.CreatedBy}) {
			return fail("FORBIDDEN")
		}
		for field := range values {
			found := false
			for _, definition := range target.Fields {
				if definition["handle"] == field {
					found = true
					if definition["active"] == false || definition["type"] == "FILE" || definition["multi"] == true || (kind == "ASSIGN" && definition["type"] != "USER") {
						return fail("VALIDATION_ERROR")
					}
				}
			}
			if !found {
				return fail("VALIDATION_ERROR")
			}
		}
		if len(cmpFieldErrors(target, values, rec.Values)) > 0 {
			return fail("VALIDATION_ERROR")
		}
		previous := map[string]any{}
		for key, v := range rec.Values {
			previous[key] = v
		}
		next := map[string]any{}
		for key, v := range rec.Values {
			next[key] = v
		}
		for key, v := range values {
			next[key] = v
		}
		rec.Values = next
		rec.Version++
		rec.UpdatedBy = actor
		rec.UpdatedAt = autNow().UTC().Format(time.RFC3339Nano)
		s.records[target.ID][id] = rec
		s.revisions[id] = append(s.revisions[id], cmpRevision{Version: rec.Version, ChangeKind: "UPDATED", ChangedBy: actor, ChangedAt: rec.UpdatedAt, Changes: cmpChanges(previous, next)})
		autQueueDomainEventLocked(s, target, rec, "UPDATED", actor)
		s.recordLocked(actor, id, "record.updated", nil)
	}
	out.Outcome = "SUCCEEDED"
	return out
}

type autCachedToken struct {
	token, key string
	expires    time.Time
}

var autTokenMutex sync.Mutex
var autTokenCaches = map[*state]autCachedToken{}

// Prevent writes or activation from introducing a live invocation cycle.
func autInvocationCycleLocked(s *state, candidate autWorkflow, live bool) string {
	key := candidate.ID
	if key == "" {
		key = "new:" + candidate.Handle
	}
	definitions := map[string]autWorkflow{key: candidate}
	for id, item := range s.workflows {
		if id == key {
			continue
		}
		if live {
			selected, ok := autSelectedLocked(s, item)
			if !ok {
				continue
			}
			item = selected
		}
		definitions[id] = item
	}
	targets := func(item autWorkflow, action map[string]any) []string {
		if !item.Trigger.Enabled {
			return nil
		}
		kind, _ := action["kind"].(string)
		namespace, module, event := item.Trigger.Namespace, item.Trigger.Module, "record.updated"
		switch kind {
		case "CREATE_RECORD":
			namespace, _ = action["namespace"].(string)
			module, _ = action["module"].(string)
			event = "record.created"
		case "SET_FIELD", "ASSIGN":
		default:
			return nil
		}
		next := []string{}
		for id, other := range definitions {
			if other.Trigger.Enabled && other.Trigger.EventType == event && other.Trigger.Namespace == namespace && other.Trigger.Module == module {
				next = append(next, id)
			}
		}
		return next
	}
	var reaches func(string, map[string]bool) bool
	reaches = func(id string, seen map[string]bool) bool {
		if id == key {
			return true
		}
		if seen[id] {
			return false
		}
		seen[id] = true
		for _, a := range definitions[id].Actions {
			for _, next := range targets(definitions[id], a) {
				if reaches(next, seen) {
					return true
				}
			}
		}
		return false
	}
	for i, a := range candidate.Actions {
		for _, next := range targets(candidate, a) {
			if reaches(next, map[string]bool{}) {
				return fmt.Sprintf("/actions/%d", i)
			}
		}
	}
	return ""
}

func autSaveExecution(s *state, e autExecution) {
	s.mu.Lock()
	defer s.mu.Unlock()
	for i, stored := range s.executions {
		if stored.ID == e.ID {
			s.executions[i] = e
			s.saveLocked()
			return
		}
	}
}
func autActionProgress(s *state, id string, position int, out autActionOutcome) {
	s.mu.Lock()
	defer s.mu.Unlock()
	for i, e := range s.executions {
		if e.ID == id && position < len(e.Actions) {
			out.Outcome = ""
			e.Actions[position] = out
			s.executions[i] = e
			s.saveLocked()
			return
		}
	}
}
