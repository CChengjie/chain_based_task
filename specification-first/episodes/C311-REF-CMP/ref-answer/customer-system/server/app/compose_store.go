package app

// Record composition (work order CMP): storage, definitions, provisioning.
//
// Composition is held in its own tables rather than in the data-access layer's dal_model /
// dal_record pair. The layer's eight field types do not include SELECT, USER, RECORD, FILE, EMAIL
// or URL, its records carry no creating or updating account, and the layer already declares a
// model named `service_area` with a different shape from the catalogue module of that handle.

import (
	"context"
	"database/sql"
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
	"sync"
	"time"
)

//go:embed composedata/translation-catalogue.json
var composeCatalogueBytes []byte

// ComposeFieldType is one of the twelve types of CMP 5.7.
var composeFieldTypes = []string{"TEXT", "INTEGER", "DECIMAL", "BOOLEAN", "DATE", "DATETIME", "EMAIL", "URL", "SELECT", "USER", "RECORD", "FILE"}

// customFieldTypes are the eight types of CMP 15.3.
var customFieldTypes = []string{"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"}

var blockKinds = []string{"RECORD_LIST", "RECORD_DETAIL", "CHART", "CONTENT", "FILE"}
var aggregations = []string{"COUNT", "SUM", "AVG", "MIN", "MAX"}
var sensitivities = []string{"PUBLIC", "INTERNAL", "RESTRICTED"}
var commentVisibilities = []string{"INTERNAL", "SHARED"}
var staffRoles = []string{"service_agent", "supervisor", "department_manager", "platform_administrator", "workflow_designer"}

var attachmentMediaTypes = []string{"image/jpeg", "image/png", "application/pdf", "text/plain",
	"application/vnd.openxmlformats-officedocument.wordprocessingml.document"}

var slugPattern = regexp.MustCompile(`^[a-z0-9-]{1,64}$`)
var handlePattern = regexp.MustCompile(`^[a-z][a-z0-9_]{0,63}$`)

// ChoiceValue is one entry of a SELECT or choice vocabulary (CMP 5.8, 15.4). Active carries CMP 6.6.
type ChoiceValue struct {
	Value  string `json:"value"`
	Active bool   `json:"active"`
}

// ComposeField is one field of a module (CMP 5.5), with the type-appropriate constraints the
// catalogue's Notes column needs (CMP/MC 2.2, 3.2).
type ComposeField struct {
	Handle     string            `json:"handle"`
	Label      string            `json:"label"`
	Labels     map[string]string `json:"labels,omitempty"`
	Type       string            `json:"type"`
	Required   bool              `json:"required"`
	Unique     bool              `json:"unique"`
	Multi      bool              `json:"multi"`
	Active     bool              `json:"active"`
	Options    []ChoiceValue     `json:"options,omitempty"`
	RefModule  string            `json:"ref_module_id,omitempty"`
	MinLength  *int              `json:"min_length,omitempty"`
	MaxLength  *int              `json:"max_length,omitempty"`
	Min        *float64          `json:"min,omitempty"`
	Max        *float64          `json:"max,omitempty"`
	Default    any               `json:"default,omitempty"`
	MaxItems   int               `json:"max_items,omitempty"`
	CustomKey  string            `json:"custom_field_key,omitempty"`
	customOnly bool
}

// RecordCondition narrows a role's authority to matching records (CMP 9.2, 9.3).
// Kind is `department`, `district` or `creator`; for the first two, Field names the record field
// whose value must be one of the caller's departments or districts.
type RecordCondition struct {
	Kind  string `json:"kind"`
	Field string `json:"field,omitempty"`
}

// RoleRule is one role's authority over a module's records (CMP 9.1).
type RoleRule struct {
	Create    bool             `json:"create"`
	Read      bool             `json:"read"`
	Update    bool             `json:"update"`
	Delete    bool             `json:"delete"`
	Condition *RecordCondition `json:"condition,omitempty"`
}

type ModuleDefinition struct {
	Name        string              `json:"name"`
	Labels      map[string]string   `json:"labels,omitempty"`
	Fields      []ComposeField      `json:"fields"`
	Permissions map[string]RoleRule `json:"permissions"`
}

type ComposeModule struct {
	ModuleID    string
	NamespaceID string
	Handle      string
	Definition  ModuleDefinition
	Version     int
	CreatedAt   time.Time
	UpdatedAt   time.Time
}

type ComposeNamespace struct {
	NamespaceID    string
	Slug           string
	Name           string
	Enabled        bool
	Version        int
	ApplicationIDs []string
	CreatedAt      time.Time
	UpdatedAt      time.Time
}

type ComposeRecord struct {
	RecordID    string
	ModuleID    string
	NamespaceID string
	Values      map[string]any
	Version     int
	CreatedAt   time.Time
	UpdatedAt   time.Time
	CreatedBy   string
	UpdatedBy   string
}

type PageBlock struct {
	Kind     string         `json:"kind"`
	Title    string         `json:"title"`
	Config   map[string]any `json:"config"`
	ModuleID string         `json:"module_id,omitempty"`
}

type PageDefinition struct {
	Title     string            `json:"title"`
	Labels    map[string]string `json:"labels,omitempty"`
	ModuleID  string            `json:"module_id,omitempty"`
	Visible   bool              `json:"visible"`
	Blocks    []PageBlock       `json:"blocks"`
	NavPos    *int              `json:"navigation_position"`
	NavParent string            `json:"navigation_parent_id,omitempty"`
}

type ComposePage struct {
	PageID      string
	NamespaceID string
	Handle      string
	Definition  PageDefinition
	Version     int
	CreatedAt   time.Time
	UpdatedAt   time.Time
}

type ChartDefinition struct {
	Name        string            `json:"name"`
	Labels      map[string]string `json:"labels,omitempty"`
	ModuleID    string            `json:"module_id"`
	Dimension   string            `json:"dimension"`
	Metric      string            `json:"metric"`
	Aggregation string            `json:"aggregation"`
}

type ComposeChart struct {
	ChartID     string
	NamespaceID string
	Handle      string
	Definition  ChartDefinition
	Version     int
	CreatedAt   time.Time
	UpdatedAt   time.Time
}

type CustomFieldDefinition struct {
	Labels    map[string]string `json:"labels"`
	ModuleID  string            `json:"module_id"`
	Type      string            `json:"type"`
	Required  bool              `json:"required"`
	Default   any               `json:"default,omitempty"`
	Active    bool              `json:"active"`
	Options   []ChoiceValue     `json:"options,omitempty"`
	MinLength *int              `json:"min_length,omitempty"`
	MaxLength *int              `json:"max_length,omitempty"`
	Min       *float64          `json:"min,omitempty"`
	Max       *float64          `json:"max,omitempty"`
}

type CustomField struct {
	Key        string
	Definition CustomFieldDefinition
	Version    int
	CreatedAt  time.Time
	UpdatedAt  time.Time
}

type ContactCategory struct {
	Code      string
	Labels    map[string]string
	Active    bool
	Position  int
	UpdatedAt time.Time
}

// ComposeStore holds everything CMP introduces.
type ComposeStore struct {
	db        *sql.DB
	store     string
	maxBytes  int64
	writeMu   sync.Mutex
	catalogue composeCatalogue
}

type composeCatalogue struct {
	Modules map[string]struct {
		Name   map[string]string            `json:"name"`
		Fields map[string]map[string]string `json:"fields"`
	} `json:"modules"`
	Pages  map[string]map[string]string `json:"pages"`
	Charts map[string]map[string]string `json:"charts"`
}

var errComposeNotFound = errors.New("compose: not found")
var errComposeStale = errors.New("compose: stale version")

func NewComposeStore(db *sql.DB, storePath string, maxBytes int64) *ComposeStore {
	store := &ComposeStore{db: db, store: storePath, maxBytes: maxBytes}
	_ = json.Unmarshal(composeCatalogueBytes, &store.catalogue)
	return store
}

const composeSchema = `
CREATE TABLE IF NOT EXISTS compose_application (
	application_id text PRIMARY KEY, handle text NOT NULL UNIQUE, name text NOT NULL,
	roles jsonb NOT NULL, position integer NOT NULL
);
CREATE TABLE IF NOT EXISTS compose_namespace (
	namespace_id text PRIMARY KEY, slug text NOT NULL UNIQUE, name text NOT NULL,
	enabled boolean NOT NULL, version integer NOT NULL, application_ids jsonb NOT NULL DEFAULT '[]',
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS compose_module (
	module_id text PRIMARY KEY, namespace_id text NOT NULL, handle text NOT NULL,
	definition jsonb NOT NULL, version integer NOT NULL,
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
	UNIQUE (namespace_id, handle)
);
CREATE TABLE IF NOT EXISTS compose_record (
	record_id text PRIMARY KEY, module_id text NOT NULL, namespace_id text NOT NULL,
	field_values jsonb NOT NULL, version integer NOT NULL,
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
	created_by text NOT NULL, updated_by text NOT NULL
);
CREATE INDEX IF NOT EXISTS compose_record_module ON compose_record (module_id);
CREATE TABLE IF NOT EXISTS compose_revision (
	record_id text NOT NULL, version integer NOT NULL, module_id text NOT NULL,
	change_kind text NOT NULL, actor_id text NOT NULL, changed_at timestamptz NOT NULL,
	changes jsonb NOT NULL, PRIMARY KEY (record_id, version)
);
CREATE TABLE IF NOT EXISTS compose_page (
	page_id text PRIMARY KEY, namespace_id text NOT NULL, handle text NOT NULL,
	definition jsonb NOT NULL, version integer NOT NULL,
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
	UNIQUE (namespace_id, handle)
);
CREATE TABLE IF NOT EXISTS compose_chart (
	chart_id text PRIMARY KEY, namespace_id text NOT NULL, handle text NOT NULL,
	definition jsonb NOT NULL, version integer NOT NULL,
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL,
	UNIQUE (namespace_id, handle)
);
CREATE TABLE IF NOT EXISTS compose_attachment (
	attachment_id text PRIMARY KEY, blob_id text NOT NULL UNIQUE, record_id text NOT NULL,
	module_id text NOT NULL, field_handle text NOT NULL, filename text NOT NULL,
	media_type text NOT NULL, size bigint NOT NULL, uploaded_by text NOT NULL,
	uploaded_at timestamptz NOT NULL, sensitivity text NOT NULL, detached boolean NOT NULL DEFAULT false
);
CREATE TABLE IF NOT EXISTS compose_comment (
	comment_id text PRIMARY KEY, record_id text NOT NULL, author_id text NOT NULL,
	body text NOT NULL, visibility text NOT NULL, created_at timestamptz NOT NULL, seq bigserial
);
CREATE TABLE IF NOT EXISTS compose_custom_field (
	field_key text PRIMARY KEY, definition jsonb NOT NULL, version integer NOT NULL,
	created_at timestamptz NOT NULL, updated_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS compose_contact_category (
	code text PRIMARY KEY, labels jsonb NOT NULL, active boolean NOT NULL, position integer NOT NULL,
	updated_at timestamptz NOT NULL
);
CREATE TABLE IF NOT EXISTS compose_provisioned (item_key text PRIMARY KEY, item_id text NOT NULL);
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS namespace_id text;
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS module_id text;
ALTER TABLE domain_event ADD COLUMN IF NOT EXISTS record_version integer;
`

// Prepare applies the composition schema and provisions the City's catalogue (CMP Section 20).
// Every step is repeatable (CMP 2.11, 20.3).
func (store *ComposeStore) Prepare(ctx context.Context) error {
	// CMP 3.4 and 3.5: the attachment store exists and is writable before health reports 200.
	if err := os.MkdirAll(store.store, 0o750); err != nil {
		return fmt.Errorf("attachment store: %w", err)
	}
	probe := filepath.Join(store.store, ".write-check")
	if err := os.WriteFile(probe, []byte("ok"), 0o600); err != nil {
		return fmt.Errorf("attachment store not writable: %w", err)
	}
	_ = os.Remove(probe)
	if _, err := store.db.ExecContext(ctx, composeSchema); err != nil {
		return err
	}
	if err := store.provisionApplications(ctx); err != nil {
		return err
	}
	if err := store.provisionContactCategories(ctx); err != nil {
		return err
	}
	return store.provisionCatalogue(ctx)
}

func (store *ComposeStore) claimProvision(ctx context.Context, tx *sql.Tx, key, id string) (bool, string, error) {
	var existing string
	err := tx.QueryRowContext(ctx, `SELECT item_id FROM compose_provisioned WHERE item_key = $1`, key).Scan(&existing)
	if err == nil {
		return false, existing, nil
	}
	if !errors.Is(err, sql.ErrNoRows) {
		return false, "", err
	}
	_, err = tx.ExecContext(ctx, `INSERT INTO compose_provisioned (item_key, item_id) VALUES ($1, $2)`, key, id)
	return err == nil, id, err
}

// The applications fixed by the module catalogue.
func (store *ComposeStore) provisionApplications(ctx context.Context) error {
	apps := []struct {
		id, handle, name string
		roles            []string
		position         int
	}{
		{"app_staff", "staff", "Staff workspace", staffRoles, 1},
		{"app_admin", "admin", "Administration", []string{"platform_administrator"}, 2},
	}
	for _, app := range apps {
		roles, _ := json.Marshal(app.roles)
		if _, err := store.db.ExecContext(ctx, `INSERT INTO compose_application (application_id, handle, name, roles, position)
			VALUES ($1,$2,$3,$4,$5) ON CONFLICT (application_id) DO NOTHING`, app.id, app.handle, app.name, roles, app.position); err != nil {
			return err
		}
	}
	return nil
}

// The initial categories and labels fixed by the module catalogue.
var initialContactCategories = []struct {
	code   string
	labels map[string]string
}{
	{"RESIDENT", map[string]string{"EN": "Resident", "ES": "Residente", "VI": "Cư dân"}},
	{"BUSINESS", map[string]string{"EN": "Business", "ES": "Empresa", "VI": "Doanh nghiệp"}},
	{"BUSINESS_OWNER", map[string]string{"EN": "Business owner", "ES": "Propietario de empresa", "VI": "Chủ doanh nghiệp"}},
	{"VETERAN", map[string]string{"EN": "Veteran", "ES": "Veterano", "VI": "Cựu chiến binh"}},
	{"NEIGHBORHOOD_ASSOCIATION", map[string]string{"EN": "Neighborhood association", "ES": "Asociación vecinal", "VI": "Hội khu phố"}},
	{"GOVERNMENT", map[string]string{"EN": "Government", "ES": "Gobierno", "VI": "Chính quyền"}},
	{"OTHER", map[string]string{"EN": "Other", "ES": "Otro", "VI": "Khác"}},
}

func (store *ComposeStore) provisionContactCategories(ctx context.Context) error {
	for index, category := range initialContactCategories {
		labels, _ := json.Marshal(category.labels)
		if _, err := store.db.ExecContext(ctx, `INSERT INTO compose_contact_category (code, labels, active, position, updated_at)
			VALUES ($1,$2,true,$3,now()) ON CONFLICT (code) DO NOTHING`, category.code, labels, index+1); err != nil {
			return err
		}
	}
	return nil
}

func intPtr(value int) *int           { return &value }
func floatPtr(value float64) *float64 { return &value }
func choices(values ...string) []ChoiceValue {
	out := make([]ChoiceValue, 0, len(values))
	for _, value := range values {
		out = append(out, ChoiceValue{Value: value, Active: true})
	}
	return out
}

func (store *ComposeStore) catalogueLabels(module, field string) map[string]string {
	entry, ok := store.catalogue.Modules[module]
	if !ok {
		return nil
	}
	if field == "" {
		return entry.Name
	}
	return entry.Fields[field]
}

// provisionCatalogue creates the CMP/MC namespace, modules, pages and chart once. Each item is
// claimed in compose_provisioned, so an item an administrator later changed or removed is neither
// replaced nor recreated (CMP 20.3, 20.4, 20.6).
func (store *ComposeStore) provisionCatalogue(ctx context.Context) error {
	store.writeMu.Lock()
	defer store.writeMu.Unlock()
	tx, err := store.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err := tx.ExecContext(ctx, `SELECT pg_advisory_xact_lock(311020)`); err != nil {
		return err
	}
	now := time.Now().UTC()

	created, namespaceID, err := store.claimProvision(ctx, tx, "namespace:city311", randomToken("ns_"))
	if err != nil {
		return err
	}
	if created {
		apps, _ := json.Marshal([]string{"app_staff"})
		if _, err := tx.ExecContext(ctx, `INSERT INTO compose_namespace (namespace_id, slug, name, enabled, version, application_ids, created_at, updated_at)
			VALUES ($1,'city311','City311',true,1,$2,$3,$3)`, namespaceID, apps, now); err != nil {
			return err
		}
	}

	allCRUD := RoleRule{Create: true, Read: true, Update: true, Delete: true}
	readOnly := RoleRule{Read: true}
	contactFields := []ComposeField{
		{Handle: "department_code", Type: "SELECT", Required: true, Options: choices("PUBLIC_WORKS", "STREETS", "SANITATION", "GENERAL_SERVICES")},
		{Handle: "contact_name", Type: "TEXT", Required: true, MinLength: intPtr(1), MaxLength: intPtr(120)},
		{Handle: "contact_email", Type: "EMAIL", Required: true, Unique: true},
		{Handle: "contact_phone", Type: "TEXT", MinLength: intPtr(1), MaxLength: intPtr(32)},
		{Handle: "role_title", Type: "TEXT", MinLength: intPtr(1), MaxLength: intPtr(120)},
		{Handle: "after_hours", Type: "BOOLEAN", Default: false},
		{Handle: "notes", Type: "TEXT", MinLength: intPtr(1), MaxLength: intPtr(2000)},
	}
	contactPerms := map[string]RoleRule{
		"platform_administrator": allCRUD,
		"department_manager":     {Create: true, Read: true, Update: true, Condition: &RecordCondition{Kind: "department", Field: "department_code"}},
		"supervisor":             readOnly,
		"service_agent":          readOnly,
	}
	contactID, err := store.provisionModule(ctx, tx, namespaceID, "department_contact", contactFields, contactPerms, now)
	if err != nil {
		return err
	}
	areaFields := []ComposeField{
		{Handle: "district_code", Type: "SELECT", Required: true, Unique: true, Options: choices("NORTH", "CENTRAL", "SOUTH")},
		{Handle: "display_name", Type: "TEXT", Required: true, MinLength: intPtr(1), MaxLength: intPtr(120)},
		{Handle: "population", Type: "INTEGER", Min: floatPtr(0)},
		{Handle: "collection_day", Type: "SELECT", Options: choices("MON", "TUE", "WED", "THU", "FRI")},
		{Handle: "depot_contact", Type: "RECORD", RefModule: contactID},
		{Handle: "boundary_notes", Type: "TEXT", MinLength: intPtr(1), MaxLength: intPtr(2000)},
		{Handle: "map_extract", Type: "FILE", Multi: true, MaxItems: 5},
	}
	areaPerms := map[string]RoleRule{"platform_administrator": allCRUD}
	for _, role := range staffRoles {
		if role != "platform_administrator" {
			areaPerms[role] = readOnly
		}
	}
	areaID, err := store.provisionModule(ctx, tx, namespaceID, "service_area", areaFields, areaPerms, now)
	if err != nil {
		return err
	}

	pages := []struct {
		handle, module, kind string
		position             *int
	}{
		{"department_contacts", contactID, "RECORD_LIST", intPtr(1)},
		{"service_areas", areaID, "RECORD_LIST", intPtr(2)},
		{"service_area_detail", areaID, "RECORD_DETAIL", nil},
	}
	for _, page := range pages {
		labels := store.catalogue.Pages[page.handle]
		definition := PageDefinition{Title: labels["EN"], Labels: labels, ModuleID: page.module, Visible: true, NavPos: page.position,
			Blocks: []PageBlock{{Kind: page.kind, Title: labels["EN"], ModuleID: page.module, Config: map[string]any{}}}}
		created, pageID, err := store.claimProvision(ctx, tx, "page:"+page.handle, randomToken("pg_"))
		if err != nil {
			return err
		}
		if created {
			payload, _ := json.Marshal(definition)
			if _, err := tx.ExecContext(ctx, `INSERT INTO compose_page (page_id, namespace_id, handle, definition, version, created_at, updated_at)
				VALUES ($1,$2,$3,$4,1,$5,$5)`, pageID, namespaceID, page.handle, payload, now); err != nil {
				return err
			}
		}
	}
	chartLabels := store.catalogue.Charts["contacts_by_department"]
	created, chartID, err := store.claimProvision(ctx, tx, "chart:contacts_by_department", randomToken("ch_"))
	if err != nil {
		return err
	}
	if created {
		payload, _ := json.Marshal(ChartDefinition{Name: chartLabels["EN"], Labels: chartLabels, ModuleID: contactID,
			Dimension: "department_code", Metric: "count", Aggregation: "COUNT"})
		if _, err := tx.ExecContext(ctx, `INSERT INTO compose_chart (chart_id, namespace_id, handle, definition, version, created_at, updated_at)
			VALUES ($1,$2,'contacts_by_department',$3,1,$4,$4)`, chartID, namespaceID, payload, now); err != nil {
			return err
		}
	}
	return tx.Commit()
}

func (store *ComposeStore) provisionModule(ctx context.Context, tx *sql.Tx, namespaceID, handle string, fields []ComposeField, perms map[string]RoleRule, now time.Time) (string, error) {
	created, moduleID, err := store.claimProvision(ctx, tx, "module:"+handle, randomToken("mod_"))
	if err != nil || !created {
		return moduleID, err
	}
	for index := range fields {
		fields[index].Active = true
		fields[index].Labels = store.catalogueLabels(handle, fields[index].Handle)
		fields[index].Label = fields[index].Labels["EN"]
	}
	names := store.catalogueLabels(handle, "")
	definition := ModuleDefinition{Name: names["EN"], Labels: names, Fields: fields, Permissions: perms}
	payload, _ := json.Marshal(definition)
	_, err = tx.ExecContext(ctx, `INSERT INTO compose_module (module_id, namespace_id, handle, definition, version, created_at, updated_at)
		VALUES ($1,$2,$3,$4,1,$5,$5)`, moduleID, namespaceID, handle, payload, now)
	return moduleID, err
}

// ---------------------------------------------------------------------------
// Reads.

type rowScanner interface{ Scan(...any) error }

func scanNamespace(row rowScanner) (*ComposeNamespace, error) {
	namespace := &ComposeNamespace{}
	var apps []byte
	if err := row.Scan(&namespace.NamespaceID, &namespace.Slug, &namespace.Name, &namespace.Enabled, &namespace.Version, &apps, &namespace.CreatedAt, &namespace.UpdatedAt); err != nil {
		return nil, err
	}
	_ = json.Unmarshal(apps, &namespace.ApplicationIDs)
	return namespace, nil
}

const namespaceColumns = `namespace_id, slug, name, enabled, version, application_ids, created_at, updated_at`

func (store *ComposeStore) Namespaces(ctx context.Context) ([]*ComposeNamespace, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT `+namespaceColumns+` FROM compose_namespace ORDER BY slug`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ComposeNamespace{}
	for rows.Next() {
		namespace, err := scanNamespace(rows)
		if err != nil {
			return nil, err
		}
		out = append(out, namespace)
	}
	return out, rows.Err()
}

func (store *ComposeStore) Namespace(ctx context.Context, q queryRower, id string) (*ComposeNamespace, error) {
	namespace, err := scanNamespace(q.QueryRowContext(ctx, `SELECT `+namespaceColumns+` FROM compose_namespace WHERE namespace_id = $1`, id))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return namespace, err
}

type queryRower interface {
	QueryRowContext(context.Context, string, ...any) *sql.Row
}

func scanModule(row rowScanner) (*ComposeModule, error) {
	module := &ComposeModule{}
	var payload []byte
	if err := row.Scan(&module.ModuleID, &module.NamespaceID, &module.Handle, &payload, &module.Version, &module.CreatedAt, &module.UpdatedAt); err != nil {
		return nil, err
	}
	if err := json.Unmarshal(payload, &module.Definition); err != nil {
		return nil, err
	}
	return module, nil
}

const moduleColumns = `module_id, namespace_id, handle, definition, version, created_at, updated_at`

func (store *ComposeStore) Modules(ctx context.Context, namespaceID string) ([]*ComposeModule, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT `+moduleColumns+` FROM compose_module WHERE namespace_id = $1 ORDER BY handle`, namespaceID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ComposeModule{}
	for rows.Next() {
		module, err := scanModule(rows)
		if err != nil {
			return nil, err
		}
		out = append(out, module)
	}
	return out, rows.Err()
}

func (store *ComposeStore) Module(ctx context.Context, q queryRower, namespaceID, moduleID string) (*ComposeModule, error) {
	module, err := scanModule(q.QueryRowContext(ctx, `SELECT `+moduleColumns+` FROM compose_module WHERE namespace_id = $1 AND module_id = $2`, namespaceID, moduleID))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return module, err
}

func (store *ComposeStore) ModuleByID(ctx context.Context, moduleID string) (*ComposeModule, error) {
	module, err := scanModule(store.db.QueryRowContext(ctx, `SELECT `+moduleColumns+` FROM compose_module WHERE module_id = $1`, moduleID))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return module, err
}

// EffectiveFields is the module's own fields followed by the custom fields defined on it (CMP 15.6).
func (store *ComposeStore) EffectiveFields(ctx context.Context, module *ComposeModule) ([]ComposeField, error) {
	fields := slices.Clone(module.Definition.Fields)
	customs, err := store.CustomFields(ctx)
	if err != nil {
		return nil, err
	}
	for _, custom := range customs {
		if custom.Definition.ModuleID != module.ModuleID {
			continue
		}
		fields = append(fields, custom.asField())
	}
	return fields, nil
}

func (custom *CustomField) asField() ComposeField {
	definition := custom.Definition
	field := ComposeField{Handle: custom.Key, Label: definition.Labels["EN"], Labels: definition.Labels, Required: definition.Required,
		Active: definition.Active, Options: definition.Options, MinLength: definition.MinLength, MaxLength: definition.MaxLength,
		Min: definition.Min, Max: definition.Max, Default: definition.Default, CustomKey: custom.Key, customOnly: true}
	switch definition.Type {
	case "SINGLE_CHOICE":
		field.Type = "SELECT"
	case "MULTI_CHOICE":
		field.Type, field.Multi = "SELECT", true
	default:
		field.Type = definition.Type
	}
	return field
}

func scanRecord(row rowScanner) (*ComposeRecord, error) {
	record := &ComposeRecord{}
	var payload []byte
	if err := row.Scan(&record.RecordID, &record.ModuleID, &record.NamespaceID, &payload, &record.Version, &record.CreatedAt, &record.UpdatedAt, &record.CreatedBy, &record.UpdatedBy); err != nil {
		return nil, err
	}
	record.Values = map[string]any{}
	if err := json.Unmarshal(payload, &record.Values); err != nil {
		return nil, err
	}
	return record, nil
}

const recordColumns = `record_id, module_id, namespace_id, field_values, version, created_at, updated_at, created_by, updated_by`

func (store *ComposeStore) Records(ctx context.Context, moduleID string) ([]*ComposeRecord, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT `+recordColumns+` FROM compose_record WHERE module_id = $1 ORDER BY record_id`, moduleID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ComposeRecord{}
	for rows.Next() {
		record, err := scanRecord(rows)
		if err != nil {
			return nil, err
		}
		out = append(out, record)
	}
	return out, rows.Err()
}

func (store *ComposeStore) Record(ctx context.Context, q queryRower, moduleID, recordID string, lock bool) (*ComposeRecord, error) {
	statement := `SELECT ` + recordColumns + ` FROM compose_record WHERE module_id = $1 AND record_id = $2`
	if lock {
		statement += ` FOR UPDATE`
	}
	record, err := scanRecord(q.QueryRowContext(ctx, statement, moduleID, recordID))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return record, err
}

func scanPage(row rowScanner) (*ComposePage, error) {
	page := &ComposePage{}
	var payload []byte
	if err := row.Scan(&page.PageID, &page.NamespaceID, &page.Handle, &payload, &page.Version, &page.CreatedAt, &page.UpdatedAt); err != nil {
		return nil, err
	}
	return page, json.Unmarshal(payload, &page.Definition)
}

const pageColumns = `page_id, namespace_id, handle, definition, version, created_at, updated_at`

func (store *ComposeStore) Pages(ctx context.Context, namespaceID string) ([]*ComposePage, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT `+pageColumns+` FROM compose_page WHERE namespace_id = $1 ORDER BY handle`, namespaceID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ComposePage{}
	for rows.Next() {
		page, err := scanPage(rows)
		if err != nil {
			return nil, err
		}
		out = append(out, page)
	}
	return out, rows.Err()
}

func (store *ComposeStore) Page(ctx context.Context, namespaceID, pageID string) (*ComposePage, error) {
	page, err := scanPage(store.db.QueryRowContext(ctx, `SELECT `+pageColumns+` FROM compose_page WHERE namespace_id = $1 AND page_id = $2`, namespaceID, pageID))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return page, err
}

func scanChart(row rowScanner) (*ComposeChart, error) {
	chart := &ComposeChart{}
	var payload []byte
	if err := row.Scan(&chart.ChartID, &chart.NamespaceID, &chart.Handle, &payload, &chart.Version, &chart.CreatedAt, &chart.UpdatedAt); err != nil {
		return nil, err
	}
	return chart, json.Unmarshal(payload, &chart.Definition)
}

const chartColumns = `chart_id, namespace_id, handle, definition, version, created_at, updated_at`

func (store *ComposeStore) Charts(ctx context.Context, namespaceID string) ([]*ComposeChart, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT `+chartColumns+` FROM compose_chart WHERE namespace_id = $1 ORDER BY handle`, namespaceID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ComposeChart{}
	for rows.Next() {
		chart, err := scanChart(rows)
		if err != nil {
			return nil, err
		}
		out = append(out, chart)
	}
	return out, rows.Err()
}

func (store *ComposeStore) Chart(ctx context.Context, namespaceID, chartID string) (*ComposeChart, error) {
	chart, err := scanChart(store.db.QueryRowContext(ctx, `SELECT `+chartColumns+` FROM compose_chart WHERE namespace_id = $1 AND chart_id = $2`, namespaceID, chartID))
	if errors.Is(err, sql.ErrNoRows) {
		return nil, errComposeNotFound
	}
	return chart, err
}

func (store *ComposeStore) CustomFields(ctx context.Context) ([]*CustomField, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT field_key, definition, version, created_at, updated_at FROM compose_custom_field ORDER BY field_key`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*CustomField{}
	for rows.Next() {
		custom := &CustomField{}
		var payload []byte
		if err := rows.Scan(&custom.Key, &payload, &custom.Version, &custom.CreatedAt, &custom.UpdatedAt); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(payload, &custom.Definition); err != nil {
			return nil, err
		}
		out = append(out, custom)
	}
	return out, rows.Err()
}

func (store *ComposeStore) ContactCategories(ctx context.Context) ([]*ContactCategory, error) {
	rows, err := store.db.QueryContext(ctx, `SELECT code, labels, active, position, updated_at FROM compose_contact_category ORDER BY position, code`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	out := []*ContactCategory{}
	for rows.Next() {
		category := &ContactCategory{}
		var labels []byte
		if err := rows.Scan(&category.Code, &labels, &category.Active, &category.Position, &category.UpdatedAt); err != nil {
			return nil, err
		}
		_ = json.Unmarshal(labels, &category.Labels)
		out = append(out, category)
	}
	return out, rows.Err()
}

// contactCategoryState is consulted by the accepted system's profile and import paths. Run points
// it at the composition store; until then (and in unit tests) it answers from the initial set.
var contactCategoryState = func(code string) (bool, bool) { return (*ComposeStore)(nil).CategoryState(context.Background(), code) }

// CategoryState reports whether a contact category exists and whether it is active (CMP 16.7).
func (store *ComposeStore) CategoryState(ctx context.Context, code string) (exists, active bool) {
	if store == nil {
		return slices.Contains([]string{"RESIDENT", "BUSINESS", "BUSINESS_OWNER", "VETERAN", "NEIGHBORHOOD_ASSOCIATION", "GOVERNMENT", "OTHER"}, code), true
	}
	err := store.db.QueryRowContext(ctx, `SELECT active FROM compose_contact_category WHERE code = $1`, code).Scan(&active)
	return err == nil, active
}

// ---------------------------------------------------------------------------
// Attachment bytes (CMP 13.2, 13.11). Bytes are written under a blob identifier distinct from the
// attachment identifier, before the record transaction commits, and removed if it does not.

func (store *ComposeStore) writeBlob(blobID string, body []byte) error {
	return os.WriteFile(filepath.Join(store.store, blobID), body, 0o600)
}

func (store *ComposeStore) readBlob(blobID string) ([]byte, error) {
	return os.ReadFile(filepath.Join(store.store, blobID))
}

func (store *ComposeStore) removeBlob(blobID string) {
	_ = os.Remove(filepath.Join(store.store, blobID))
}

func composeLabel(labels map[string]string, language, fallback string) string {
	if text := labels[language]; text != "" {
		return text
	}
	if text := labels["EN"]; text != "" {
		return text
	}
	return fallback
}

func lowerTrim(value string) string { return strings.ToLower(strings.TrimSpace(value)) }
