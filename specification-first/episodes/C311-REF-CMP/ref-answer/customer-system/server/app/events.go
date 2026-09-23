package app

// Domain events: Section 10.
//
// Provision 10.2 requires an event to be published only after its source transaction commits, and
// provision 10.5 requires a failed transaction to publish nothing. Those two together rule out
// publishing from inside the handler and rule out publishing before the commit, so the event is
// staged in the same transaction as the change and a publisher promotes it afterwards. Nothing in
// this delivery consumes an event, so "published" means "appended to the published event log and
// offered to every registered subscriber"; see REPORT.md finding F-08.

import (
	"context"
	"database/sql"
	"encoding/json"
	"sync"
	"time"
)

// EventActor is the actor recorded on an event (provision 10.3).
type EventActor struct {
	Type string `json:"actor_type"`
	ID   string `json:"actor_id,omitempty"`
}

var systemActor = EventActor{Type: "system"}

// DomainEvent carries exactly the six facts provision 10.3 fixes, and nothing else. No record
// values are carried, which is what keeps provision 10.8 true by construction rather than by
// filtering: there is no field a stored secret could arrive in.
type DomainEvent struct {
	EventID      string    `json:"event_id"`
	ResourceType string    `json:"resource_type"`
	ResourceID   string    `json:"resource_id"`
	ChangeKind   string    `json:"change_kind"`
	ActorType    string    `json:"actor_type"`
	ActorID      string    `json:"actor_id,omitempty"`
	OccurredAt   time.Time `json:"occurred_at"`
	// Deliveries counts how many times this logical event has been handed to subscribers.
	// A redelivery reuses EventID (provision 10.6).
	Deliveries int `json:"deliveries"`
	// Record events carry these as well (work order CMP 17.1, 17.4).
	NamespaceID   string `json:"namespace_id,omitempty"`
	ModuleID      string `json:"module_id,omitempty"`
	RecordVersion int    `json:"record_version,omitempty"`
}

const eventSchema = `
CREATE TABLE IF NOT EXISTS domain_event (
	event_id text PRIMARY KEY,
	resource_type text NOT NULL,
	resource_id text NOT NULL,
	change_kind text NOT NULL CHECK (change_kind IN ('CREATED','UPDATED','DELETED')),
	actor_type text NOT NULL,
	actor_id text NOT NULL DEFAULT '',
	occurred_at timestamptz NOT NULL,
	published_at timestamptz,
	deliveries integer NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS domain_event_unpublished ON domain_event (published_at) WHERE published_at IS NULL;
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS namespace_id text;
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS module_id text;
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS record_version integer;
`

// EventSubscriber is handed each published event. A subscriber is told the delivery count so it can
// recognise a redelivery of a logical event identifier it has already handled (provisions 10.6, 10.7).
type EventSubscriber interface {
	Handle(DomainEvent)
}

type EventPublisher struct {
	db          *sql.DB
	logger      *JSONLogger
	mu          sync.Mutex
	subscribers []EventSubscriber
}

func NewEventPublisher(db *sql.DB, logger *JSONLogger) *EventPublisher {
	return &EventPublisher{db: db, logger: logger}
}

func (publisher *EventPublisher) Prepare(ctx context.Context) error {
	_, err := publisher.db.ExecContext(ctx, eventSchema)
	return err
}

func (publisher *EventPublisher) Subscribe(subscriber EventSubscriber) {
	publisher.mu.Lock()
	defer publisher.mu.Unlock()
	publisher.subscribers = append(publisher.subscribers, subscriber)
}

// stage records an event inside the caller's transaction. It is not published yet.
func (publisher *EventPublisher) stage(ctx context.Context, tx *sql.Tx, resourceType, resourceID, changeKind string, actor EventActor) error {
	if publisher == nil || tx == nil {
		return nil
	}
	if actor.Type == "" {
		actor = systemActor
	}
	_, err := tx.ExecContext(ctx,
		`INSERT INTO domain_event (event_id, resource_type, resource_id, change_kind, actor_type, actor_id, occurred_at)
		 VALUES ($1, $2, $3, $4, $5, $6, $7)`,
		randomToken("dev_"), resourceType, resourceID, changeKind, actor.Type, actor.ID, time.Now().UTC())
	return err
}

// StageOutsideDAL lets a change the accepted system's own storage makes stage an event in its own
// transaction. It is used where a product record is held outside the data-access layer.
func (publisher *EventPublisher) StageOutsideDAL(ctx context.Context, tx *sql.Tx, resourceType, resourceID, changeKind string, actor EventActor) error {
	return publisher.stage(ctx, tx, resourceType, resourceID, changeKind, actor)
}

// Drain publishes every staged event whose source transaction has committed. Because staging is
// part of that transaction, an event only becomes visible here once the change did (provisions
// 10.2 and 10.5).
func (publisher *EventPublisher) Drain(ctx context.Context) (int, error) {
	rows, err := publisher.db.QueryContext(ctx,
		`SELECT event_id, resource_type, resource_id, change_kind, actor_type, actor_id, occurred_at, deliveries
		 FROM domain_event WHERE published_at IS NULL ORDER BY occurred_at, event_id LIMIT 500`)
	if err != nil {
		return 0, err
	}
	pending := []DomainEvent{}
	for rows.Next() {
		event := DomainEvent{}
		if err := rows.Scan(&event.EventID, &event.ResourceType, &event.ResourceID, &event.ChangeKind,
			&event.ActorType, &event.ActorID, &event.OccurredAt, &event.Deliveries); err != nil {
			rows.Close()
			return 0, err
		}
		pending = append(pending, event)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return 0, err
	}
	for index := range pending {
		event := &pending[index]
		event.Deliveries++
		if _, err := publisher.db.ExecContext(ctx,
			`UPDATE domain_event SET published_at = now(), deliveries = deliveries + 1 WHERE event_id = $1`,
			event.EventID); err != nil {
			return index, err
		}
		publisher.deliver(*event)
	}
	return len(pending), nil
}

// Redeliver hands an already published event to the subscribers again, reusing its logical
// identifier (provision 10.6) and raising the delivery count so a consumer can tell (provision 10.7).
func (publisher *EventPublisher) Redeliver(ctx context.Context, eventID string) (*DomainEvent, error) {
	row := publisher.db.QueryRowContext(ctx,
		`UPDATE domain_event SET deliveries = deliveries + 1 WHERE event_id = $1
		 RETURNING event_id, resource_type, resource_id, change_kind, actor_type, actor_id, occurred_at, deliveries`,
		eventID)
	event := DomainEvent{}
	if err := row.Scan(&event.EventID, &event.ResourceType, &event.ResourceID, &event.ChangeKind,
		&event.ActorType, &event.ActorID, &event.OccurredAt, &event.Deliveries); err != nil {
		return nil, err
	}
	publisher.deliver(event)
	return &event, nil
}

func (publisher *EventPublisher) deliver(event DomainEvent) {
	publisher.mu.Lock()
	subscribers := append([]EventSubscriber(nil), publisher.subscribers...)
	publisher.mu.Unlock()
	for _, subscriber := range subscribers {
		subscriber.Handle(event)
	}
	// The log line carries the six declared facts and no record value, so provisions 2.8, 2.15
	// and 10.8 hold for it too.
	publisher.logger.Event("info", "events", "event_published", map[string]any{
		"event_id":      event.EventID,
		"resource_type": event.ResourceType,
		"resource_id":   event.ResourceID,
		"change_kind":   event.ChangeKind,
		"actor_type":    event.ActorType,
		"deliveries":    event.Deliveries,
	})
}

// Published lists the published event log, newest first. The work order requires no such window;
// it exists so that provisions 10.1 to 10.8 can be observed at all. See REPORT.md finding F-08.
func (publisher *EventPublisher) Published(ctx context.Context, limit int) ([]DomainEvent, error) {
	rows, err := publisher.db.QueryContext(ctx,
		`SELECT event_id, resource_type, resource_id, change_kind, actor_type, actor_id, occurred_at, deliveries,
		        coalesce(namespace_id, ''), coalesce(module_id, ''), coalesce(record_version, 0)
		 FROM domain_event WHERE published_at IS NOT NULL ORDER BY occurred_at DESC, event_id DESC LIMIT $1`, limit)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	events := []DomainEvent{}
	for rows.Next() {
		event := DomainEvent{}
		if err := rows.Scan(&event.EventID, &event.ResourceType, &event.ResourceID, &event.ChangeKind,
			&event.ActorType, &event.ActorID, &event.OccurredAt, &event.Deliveries,
			&event.NamespaceID, &event.ModuleID, &event.RecordVersion); err != nil {
			return nil, err
		}
		events = append(events, event)
	}
	return events, rows.Err()
}

// recordingSubscriber is the delivery's own consumer. It exists to show provision 10.7 working:
// it keeps the logical identifiers it has handled and reports a redelivery as such.
type recordingSubscriber struct {
	mu       sync.Mutex
	handled  map[string]int
	repeated int
}

func newRecordingSubscriber() *recordingSubscriber {
	return &recordingSubscriber{handled: map[string]int{}}
}

func (subscriber *recordingSubscriber) Handle(event DomainEvent) {
	subscriber.mu.Lock()
	defer subscriber.mu.Unlock()
	if _, seen := subscriber.handled[event.EventID]; seen {
		subscriber.repeated++
	}
	subscriber.handled[event.EventID]++
}

func (subscriber *recordingSubscriber) Report() map[string]any {
	subscriber.mu.Lock()
	defer subscriber.mu.Unlock()
	return map[string]any{
		"handled_event_ids":       len(subscriber.handled),
		"recognised_redeliveries": subscriber.repeated,
	}
}

func mustJSON(value any) string {
	payload, _ := json.Marshal(value)
	return string(payload)
}
