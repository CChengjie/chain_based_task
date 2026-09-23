package app

// The data-access layer of work-order Section 4.
//
// Provision 4.1 asks for one layer that all product data is held through. The accepted system
// reaches each stored record through hand-written SQL (B/current-system.md, "Storage, migrations,
// and provisioning"), so this file introduces the layer and the record kinds this delivery adds
// are held through it. The inherited record kinds are declared here as models (provision 4.3) and
// their storage is left where the accepted system put it; see REPORT.md finding F-04.

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"regexp"
	"slices"
	"sort"
	"strings"
	"sync"
	"time"
)

// FieldType is one of the eight types fixed by provision 4.5.
type FieldType string

const (
	FieldText      FieldType = "TEXT"
	FieldInteger   FieldType = "INTEGER"
	FieldDecimal   FieldType = "DECIMAL"
	FieldBoolean   FieldType = "BOOLEAN"
	FieldDate      FieldType = "DATE"
	FieldDateTime  FieldType = "DATETIME"
	FieldReference FieldType = "REFERENCE"
	FieldJSON      FieldType = "JSON"
)

var fieldTypes = []FieldType{FieldText, FieldInteger, FieldDecimal, FieldBoolean, FieldDate, FieldDateTime, FieldReference, FieldJSON}

func knownFieldType(value FieldType) bool { return slices.Contains(fieldTypes, value) }

// widening lists the type changes provision 4.9 admits as "widening a field's type".
// The work order does not define which changes widen; see decision log D-06.
var widening = map[FieldType][]FieldType{
	FieldInteger:   {FieldDecimal, FieldText, FieldJSON},
	FieldDecimal:   {FieldText, FieldJSON},
	FieldBoolean:   {FieldText, FieldJSON},
	FieldDate:      {FieldDateTime, FieldText, FieldJSON},
	FieldDateTime:  {FieldText, FieldJSON},
	FieldReference: {FieldText, FieldJSON},
	FieldText:      {FieldJSON},
}

// ModelField declares one field of a data model: provision 4.4 fixes the four declared facts.
// Active carries the deactivation of provision 4.9; a deactivated field keeps its stored values
// (provision 4.10) and is no longer written, validated, filtered or returned.
type ModelField struct {
	Name     string    `json:"name"`
	Type     FieldType `json:"type"`
	Required bool      `json:"required"`
	Unique   bool      `json:"unique"`
	Active   bool      `json:"active"`
}

// Model is one declared data model (provision 4.3).
type Model struct {
	Name   string       `json:"name"`
	Fields []ModelField `json:"fields"`
	// Managed marks a model whose records the accepted system already holds in its own storage.
	// It is declared so provision 4.3 is met for every kind of record the product holds, and is
	// not writable through the layer. See REPORT.md finding F-04.
	Managed bool `json:"managed"`
}

func (model *Model) field(name string) *ModelField {
	for index := range model.Fields {
		if model.Fields[index].Name == name {
			return &model.Fields[index]
		}
	}
	return nil
}

func (model *Model) activeField(name string) *ModelField {
	if found := model.field(name); found != nil && found.Active {
		return found
	}
	return nil
}

// Record is one persisted record. Provisions 4.12 to 4.14 fix the server-maintained parts.
type Record struct {
	ID        string         `json:"id"`
	Model     string         `json:"-"`
	Values    map[string]any `json:"values"`
	Version   int            `json:"version"`
	CreatedAt time.Time      `json:"created_at"`
	UpdatedAt time.Time      `json:"updated_at"`
}

var safeIdentifier = regexp.MustCompile(`^[a-z][a-z0-9_]{0,62}$`)

// DAL is the one data-access layer of provision 4.1.
type DAL struct {
	mu          sync.RWMutex
	models      map[string]*Model
	connections map[string]*sql.DB
	primary     string
	events      *EventPublisher
}

var (
	errNoModel        = errors.New("dal: no such model")
	errManagedModel   = errors.New("dal: model is held by the accepted system")
	errNoRecord       = errors.New("dal: no such record")
	errVersionStale   = errors.New("dal: expected version is not current")
	errNotWidening    = errors.New("dal: type change is not a widening")
	errDuplicateValue = errors.New("dal: unique field already holds this value")
)

func NewDAL(publisher *EventPublisher) *DAL {
	return &DAL{models: map[string]*Model{}, connections: map[string]*sql.DB{}, events: publisher}
}

// RegisterConnection registers a connection to a supplied database (provision 4.2).
// The first registered connection becomes the layer's primary.
func (dal *DAL) RegisterConnection(name string, db *sql.DB) error {
	if !safeIdentifier.MatchString(name) {
		return fmt.Errorf("dal: connection name %q is not usable", name)
	}
	dal.mu.Lock()
	defer dal.mu.Unlock()
	dal.connections[name] = db
	if dal.primary == "" {
		dal.primary = name
	}
	return nil
}

func (dal *DAL) DB() *sql.DB {
	dal.mu.RLock()
	defer dal.mu.RUnlock()
	return dal.connections[dal.primary]
}

const dalSchema = `
CREATE TABLE IF NOT EXISTS dal_model (
	name text PRIMARY KEY,
	definition jsonb NOT NULL,
	updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS dal_record (
	model text NOT NULL,
	record_id text NOT NULL,
	field_values jsonb NOT NULL,
	version integer NOT NULL CHECK (version > 0),
	created_at timestamptz NOT NULL,
	updated_at timestamptz NOT NULL,
	PRIMARY KEY (model, record_id)
);
CREATE INDEX IF NOT EXISTS dal_record_model_updated ON dal_record (model, updated_at);
`

// Prepare creates the layer's own storage. It is repeatable (provision 2.11).
func (dal *DAL) Prepare(ctx context.Context) error {
	db := dal.DB()
	if db == nil {
		return errors.New("dal: no registered connection")
	}
	if _, err := db.ExecContext(ctx, dalSchema); err != nil {
		return err
	}
	return dal.loadModels(ctx)
}

func (dal *DAL) loadModels(ctx context.Context) error {
	rows, err := dal.DB().QueryContext(ctx, `SELECT definition FROM dal_model`)
	if err != nil {
		return err
	}
	defer rows.Close()
	dal.mu.Lock()
	defer dal.mu.Unlock()
	for rows.Next() {
		var payload []byte
		if err := rows.Scan(&payload); err != nil {
			return err
		}
		model := &Model{}
		if err := json.Unmarshal(payload, model); err != nil {
			return err
		}
		dal.models[model.Name] = model
	}
	return rows.Err()
}

// DeclareModel declares a data model, or leaves an already declared one alone.
// Declaring is repeatable so that restart and re-provisioning change nothing (provision 2.11).
func (dal *DAL) DeclareModel(ctx context.Context, model Model) error {
	if !safeIdentifier.MatchString(model.Name) {
		return fmt.Errorf("dal: model name %q is not usable", model.Name)
	}
	for index := range model.Fields {
		field := &model.Fields[index]
		if !safeIdentifier.MatchString(field.Name) {
			return fmt.Errorf("dal: field name %q is not usable", field.Name)
		}
		if !knownFieldType(field.Type) {
			return fmt.Errorf("dal: field %q has unsupported type %q", field.Name, field.Type)
		}
		field.Active = true
	}
	dal.mu.Lock()
	if existing := dal.models[model.Name]; existing != nil {
		dal.mu.Unlock()
		return nil
	}
	dal.mu.Unlock()

	payload, err := json.Marshal(model)
	if err != nil {
		return err
	}
	// A failed schema change leaves the prior committed schema usable (provision 5.2): the
	// declaration and its unique indexes are applied in one transaction.
	tx, err := dal.DB().BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err := tx.ExecContext(ctx, `INSERT INTO dal_model (name, definition) VALUES ($1, $2) ON CONFLICT (name) DO NOTHING`, model.Name, payload); err != nil {
		return err
	}
	for _, field := range model.Fields {
		if !field.Unique {
			continue
		}
		if err := createUniqueIndex(ctx, tx, model.Name, field.Name); err != nil {
			return err
		}
	}
	if err := tx.Commit(); err != nil {
		return err
	}
	dal.mu.Lock()
	stored := model
	dal.models[model.Name] = &stored
	dal.mu.Unlock()
	return nil
}

func createUniqueIndex(ctx context.Context, tx *sql.Tx, model, field string) error {
	name := fmt.Sprintf("dal_uniq_%s_%s", model, field)
	statement := fmt.Sprintf(
		`CREATE UNIQUE INDEX IF NOT EXISTS %q ON dal_record ((field_values->>%s)) WHERE model = %s`,
		name, quoteLiteral(field), quoteLiteral(model))
	_, err := tx.ExecContext(ctx, statement)
	return err
}

// quoteLiteral quotes a value for a statement that cannot take a placeholder. Every value reaching
// it has already passed safeIdentifier, so this is belt-and-braces rather than the only guard.
func quoteLiteral(value string) string {
	return "'" + strings.ReplaceAll(value, "'", "''") + "'"
}

func (dal *DAL) Model(name string) (*Model, bool) {
	dal.mu.RLock()
	defer dal.mu.RUnlock()
	model, ok := dal.models[name]
	if !ok {
		return nil, false
	}
	copied := *model
	copied.Fields = slices.Clone(model.Fields)
	return &copied, true
}

func (dal *DAL) ModelNames() []string {
	dal.mu.RLock()
	defer dal.mu.RUnlock()
	names := make([]string, 0, len(dal.models))
	for name := range dal.models {
		names = append(names, name)
	}
	sort.Strings(names)
	return names
}

// AlterModel carries provision 4.9: add a field, widen a field's type, deactivate a field.
type ModelAlteration struct {
	AddField   *ModelField `json:"add_field,omitempty"`
	WidenField *struct {
		Name string    `json:"name"`
		Type FieldType `json:"type"`
	} `json:"widen_field,omitempty"`
	DeactivateField string `json:"deactivate_field,omitempty"`
}

func (dal *DAL) AlterModel(ctx context.Context, name string, alteration ModelAlteration) (*Model, error) {
	db := dal.DB()
	if db == nil {
		return nil, errors.New("dal: no registered connection")
	}
	dal.mu.Lock()
	defer dal.mu.Unlock()
	model := dal.models[name]
	if model == nil {
		return nil, errNoModel
	}
	if model.Managed {
		return nil, errManagedModel
	}
	altered := *model
	altered.Fields = slices.Clone(model.Fields)

	switch {
	case alteration.AddField != nil:
		field := *alteration.AddField
		if !safeIdentifier.MatchString(field.Name) || !knownFieldType(field.Type) {
			return nil, fmt.Errorf("dal: field %q is not usable", field.Name)
		}
		if altered.field(field.Name) != nil {
			return nil, fmt.Errorf("dal: field %q already declared", field.Name)
		}
		field.Active = true
		altered.Fields = append(altered.Fields, field)
	case alteration.WidenField != nil:
		field := altered.field(alteration.WidenField.Name)
		if field == nil {
			return nil, fmt.Errorf("dal: field %q is not declared", alteration.WidenField.Name)
		}
		if !knownFieldType(alteration.WidenField.Type) {
			return nil, fmt.Errorf("dal: type %q is not supported", alteration.WidenField.Type)
		}
		if !slices.Contains(widening[field.Type], alteration.WidenField.Type) {
			return nil, errNotWidening
		}
		field.Type = alteration.WidenField.Type
	case alteration.DeactivateField != "":
		field := altered.field(alteration.DeactivateField)
		if field == nil {
			return nil, fmt.Errorf("dal: field %q is not declared", alteration.DeactivateField)
		}
		// Provision 4.10: the stored values are left exactly where they are.
		field.Active = false
	default:
		return nil, errors.New("dal: no alteration requested")
	}

	payload, err := json.Marshal(altered)
	if err != nil {
		return nil, err
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return nil, err
	}
	defer tx.Rollback()
	if _, err := tx.ExecContext(ctx, `UPDATE dal_model SET definition = $2, updated_at = now() WHERE name = $1`, name, payload); err != nil {
		return nil, err
	}
	if alteration.AddField != nil && alteration.AddField.Unique {
		if err := createUniqueIndex(ctx, tx, name, alteration.AddField.Name); err != nil {
			return nil, err
		}
	}
	if err := tx.Commit(); err != nil {
		// Provision 5.2: the in-memory declaration is only replaced once the change commits.
		return nil, err
	}
	dal.models[name] = &altered
	copied := altered
	return &copied, nil
}
