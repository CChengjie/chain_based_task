package app

// Asynchronous operations: Section 7.

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"sync"
	"time"
)

// Operation carries exactly the nine members provision 7.4 fixes.
type Operation struct {
	OperationID string          `json:"operation_id"`
	Kind        string          `json:"kind"`
	Status      string          `json:"status"`
	Progress    int             `json:"progress"`
	Result      json.RawMessage `json:"result"`
	Error       json.RawMessage `json:"error"`
	CreatedAt   time.Time       `json:"created_at"`
	UpdatedAt   time.Time       `json:"updated_at"`
	// StartedBy is not part of the representation. Provision 7.3 exposes an operation to the actor
	// that started it and provision 7.9 denies any other, so the owner is held but not returned.
	StartedBy   string `json:"-"`
	RecordCount int    `json:"-"`
}

// The five statuses of provision 7.5.
const (
	statusPending   = "PENDING"
	statusRunning   = "RUNNING"
	statusSucceeded = "SUCCEEDED"
	statusFailed    = "FAILED"
	statusCancelled = "CANCELLED"
)

// Provision 7.10 requires an operation record to survive a restart of the application container,
// so operations are held in the supplied database and not in the process.
const operationSchema = `
CREATE TABLE IF NOT EXISTS async_operation (
	operation_id text PRIMARY KEY,
	kind text NOT NULL,
	status text NOT NULL CHECK (status IN ('PENDING','RUNNING','SUCCEEDED','FAILED','CANCELLED')),
	progress integer NOT NULL CHECK (progress BETWEEN 0 AND 100),
	result jsonb,
	error jsonb,
	started_by text NOT NULL,
	created_at timestamptz NOT NULL,
	updated_at timestamptz NOT NULL
	, record_count integer NOT NULL DEFAULT 0
);
`

type Operations struct {
	db     *sql.DB
	logger *JSONLogger
	mu     sync.Mutex
}

var errNoOperation = errors.New("operations: no such operation")

func NewOperations(db *sql.DB, logger *JSONLogger) *Operations {
	return &Operations{db: db, logger: logger}
}

func (operations *Operations) Prepare(ctx context.Context) error {
	if _, err := operations.db.ExecContext(ctx, operationSchema); err != nil {
		return err
	}
	// An operation left RUNNING by a stopped container has no worker any more. Provision 7.10 only
	// requires the record to survive; it does not say what state it survives in. Leaving it RUNNING
	// for ever would be conforming and useless, so it is moved to FAILED with a sanitised reason
	// (provision 7.8). See decision log D-13.
	_, err := operations.db.ExecContext(ctx,
		`UPDATE async_operation
		 SET status = 'FAILED', updated_at = now(),
		     error = '{"code":"OPERATION_FAILED","message":"The operation did not finish before the application stopped."}'::jsonb
		 WHERE status IN ('PENDING','RUNNING')`)
	return err
}

// Start records an accepted operation. The caller returns HTTP 202 with its identifier
// (provisions 7.1 and 7.2).
func (operations *Operations) Start(ctx context.Context, kind, startedBy string, recordCount int) (*Operation, error) {
	now := time.Now().UTC()
	operation := &Operation{
		OperationID: randomToken("opr_"),
		Kind:        kind,
		Status:      statusPending,
		Progress:    0,
		CreatedAt:   now,
		UpdatedAt:   now,
		StartedBy:   startedBy,
		RecordCount: recordCount,
	}
	_, err := operations.db.ExecContext(ctx,
		`INSERT INTO async_operation (operation_id, kind, status, progress, started_by, created_at, updated_at, record_count)
		 VALUES ($1, $2, 'PENDING', 0, $3, $4, $4, $5)`,
		operation.OperationID, kind, startedBy, now, recordCount)
	if err != nil {
		return nil, err
	}
	return operation, nil
}

func (operations *Operations) Progress(ctx context.Context, id string, progress int) error {
	if progress < 0 {
		progress = 0
	}
	if progress > 100 {
		progress = 100
	}
	_, err := operations.db.ExecContext(ctx,
		`UPDATE async_operation SET status = 'RUNNING', progress = $2, updated_at = now() WHERE operation_id = $1`,
		id, progress)
	return err
}

// Succeed carries the terminal result and leaves error null (provision 7.7).
func (operations *Operations) Succeed(ctx context.Context, id string, result any) error {
	payload, err := json.Marshal(result)
	if err != nil {
		return err
	}
	_, err = operations.db.ExecContext(ctx,
		`UPDATE async_operation SET status = 'SUCCEEDED', progress = 100, result = $2, error = NULL, updated_at = now()
		 WHERE operation_id = $1`, id, payload)
	return err
}

// Fail carries a sanitised failure and leaves result null (provision 7.8). Everything reaching the
// failure value is built by this delivery from a code and a fixed message, never from a database or
// filesystem error string, so provisions 2.7 and 2.15 hold.
func (operations *Operations) Fail(ctx context.Context, id string, failure map[string]any) error {
	payload, err := json.Marshal(failure)
	if err != nil {
		return err
	}
	_, err = operations.db.ExecContext(ctx,
		`UPDATE async_operation SET status = 'FAILED', result = NULL, error = $2, updated_at = now()
		 WHERE operation_id = $1`, id, payload)
	return err
}

func (operations *Operations) Get(ctx context.Context, id string) (*Operation, error) {
	row := operations.db.QueryRowContext(ctx,
		`SELECT operation_id, kind, status, progress, result, error, started_by, created_at, updated_at, record_count
		 FROM async_operation WHERE operation_id = $1`, id)
	operation := &Operation{}
	var result, failure []byte
	if err := row.Scan(&operation.OperationID, &operation.Kind, &operation.Status, &operation.Progress,
		&result, &failure, &operation.StartedBy, &operation.CreatedAt, &operation.UpdatedAt, &operation.RecordCount); err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return nil, errNoOperation
		}
		return nil, err
	}
	operation.Result = normaliseJSON(result)
	operation.Error = normaliseJSON(failure)
	return operation, nil
}

func (operations *Operations) ListImports(ctx context.Context) ([]*Operation, error) {
	rows, err := operations.db.QueryContext(ctx,
		`SELECT operation_id, kind, status, progress, result, error, started_by, created_at, updated_at, record_count
		 FROM async_operation WHERE kind = 'import.resident_account' ORDER BY created_at DESC, operation_id ASC`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	items := []*Operation{}
	for rows.Next() {
		operation := &Operation{}
		var result, failure []byte
		if err := rows.Scan(&operation.OperationID, &operation.Kind, &operation.Status, &operation.Progress,
			&result, &failure, &operation.StartedBy, &operation.CreatedAt, &operation.UpdatedAt,
			&operation.RecordCount); err != nil {
			return nil, err
		}
		operation.Result, operation.Error = normaliseJSON(result), normaliseJSON(failure)
		items = append(items, operation)
	}
	return items, rows.Err()
}

// normaliseJSON renders a NULL column as the JSON null provisions 7.7 and 7.8 ask for, rather than
// as an omitted member.
func normaliseJSON(raw []byte) json.RawMessage {
	if len(raw) == 0 {
		return json.RawMessage("null")
	}
	return json.RawMessage(raw)
}
