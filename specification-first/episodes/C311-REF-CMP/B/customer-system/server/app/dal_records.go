package app

// Record storage and the deterministic list of Sections 4, 5 and 6.

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"fmt"
	"slices"
	"strings"
	"time"

	"github.com/lib/pq"
)

// atomic wraps a set of record changes in one transaction (provisions 5.1, 5.3, 5.4 and 5.5).
// Nothing partially applied is ever visible: either the whole function commits or nothing does.
func (dal *DAL) atomic(ctx context.Context, work func(*sql.Tx) error) error {
	db := dal.DB()
	if db == nil {
		return errors.New("dal: no registered connection")
	}
	tx, err := db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	if err := work(tx); err != nil {
		_ = tx.Rollback()
		return err
	}
	return tx.Commit()
}

func isUniqueViolation(err error) bool {
	var pgErr *pq.Error
	if errors.As(err, &pgErr) {
		return pgErr.Code == "23505"
	}
	return false
}

// Create stores one record. Provisions 4.12 to 4.14: the identifier is server-issued, opaque and
// never changes, and both instants are server-maintained.
func (dal *DAL) Create(ctx context.Context, modelName string, values map[string]any, actor EventActor) (*Record, error) {
	record, err := dal.CreateIn(ctx, nil, modelName, values, actor)
	return record, err
}

// CreateIn stores one record, joining a caller's transaction where one is given so that a set of
// changes commits or fails together (provision 5.1).
func (dal *DAL) CreateIn(ctx context.Context, tx *sql.Tx, modelName string, values map[string]any, actor EventActor) (*Record, error) {
	model, ok := dal.Model(modelName)
	if !ok {
		return nil, errNoModel
	}
	if model.Managed {
		return nil, errManagedModel
	}
	now := time.Now().UTC()
	record := &Record{
		ID:        randomToken(modelName + "_"),
		Model:     modelName,
		Values:    values,
		Version:   1,
		CreatedAt: now,
		UpdatedAt: now,
	}
	payload, err := json.Marshal(values)
	if err != nil {
		return nil, err
	}
	insert := func(tx *sql.Tx) error {
		if _, err := tx.ExecContext(ctx,
			`INSERT INTO dal_record (model, record_id, field_values, version, created_at, updated_at)
			 VALUES ($1, $2, $3, 1, $4, $4)`,
			modelName, record.ID, payload, now); err != nil {
			if isUniqueViolation(err) {
				return errDuplicateValue
			}
			return err
		}
		// Provisions 10.1, 10.2 and 10.5: the event is written inside the source transaction and
		// only becomes published once that transaction commits.
		return dal.events.stage(ctx, tx, modelName, record.ID, "CREATED", actor)
	}
	if tx != nil {
		if err := insert(tx); err != nil {
			return nil, err
		}
	} else if err := dal.atomic(ctx, insert); err != nil {
		return nil, err
	}
	return dal.decode(model, record), nil
}

// Update replaces a record's values. expectedVersion of 0 skips the check; a non-zero value that is
// not current fails with errVersionStale and changes nothing (provisions 6.4 and 6.5).
// A successful change advances the version (provision 6.6).
func (dal *DAL) Update(ctx context.Context, modelName, id string, values map[string]any, expectedVersion int, actor EventActor) (*Record, error) {
	model, ok := dal.Model(modelName)
	if !ok {
		return nil, errNoModel
	}
	if model.Managed {
		return nil, errManagedModel
	}
	var result *Record
	err := dal.atomic(ctx, func(tx *sql.Tx) error {
		var current int
		var created time.Time
		var stored []byte
		row := tx.QueryRowContext(ctx,
			`SELECT version, created_at, field_values FROM dal_record WHERE model = $1 AND record_id = $2 FOR UPDATE`,
			modelName, id)
		if err := row.Scan(&current, &created, &stored); err != nil {
			if errors.Is(err, sql.ErrNoRows) {
				return errNoRecord
			}
			return err
		}
		if expectedVersion != 0 && expectedVersion != current {
			return fmt.Errorf("%w: current %d", errVersionStale, current)
		}
		// A deactivated field's stored value is preserved (provision 4.10): it is carried over
		// rather than dropped when the record is rewritten.
		previous := map[string]any{}
		if err := json.Unmarshal(stored, &previous); err != nil {
			return err
		}
		merged := map[string]any{}
		for _, field := range model.Fields {
			if !field.Active {
				if value, ok := previous[field.Name]; ok {
					merged[field.Name] = value
				}
			}
		}
		for name, value := range values {
			merged[name] = value
		}
		payload, err := json.Marshal(merged)
		if err != nil {
			return err
		}
		now := time.Now().UTC()
		if _, err := tx.ExecContext(ctx,
			`UPDATE dal_record SET field_values = $3, version = version + 1, updated_at = $4
			 WHERE model = $1 AND record_id = $2`,
			modelName, id, payload, now); err != nil {
			if isUniqueViolation(err) {
				return errDuplicateValue
			}
			return err
		}
		if err := dal.events.stage(ctx, tx, modelName, id, "UPDATED", actor); err != nil {
			return err
		}
		result = &Record{ID: id, Model: modelName, Values: merged, Version: current + 1, CreatedAt: created, UpdatedAt: now}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return dal.decode(model, result), nil
}

func (dal *DAL) Delete(ctx context.Context, modelName, id string, expectedVersion int, actor EventActor) error {
	model, ok := dal.Model(modelName)
	if !ok {
		return errNoModel
	}
	if model.Managed {
		return errManagedModel
	}
	return dal.atomic(ctx, func(tx *sql.Tx) error {
		var current int
		row := tx.QueryRowContext(ctx, `SELECT version FROM dal_record WHERE model = $1 AND record_id = $2 FOR UPDATE`, modelName, id)
		if err := row.Scan(&current); err != nil {
			if errors.Is(err, sql.ErrNoRows) {
				return errNoRecord
			}
			return err
		}
		if expectedVersion != 0 && expectedVersion != current {
			return fmt.Errorf("%w: current %d", errVersionStale, current)
		}
		if _, err := tx.ExecContext(ctx, `DELETE FROM dal_record WHERE model = $1 AND record_id = $2`, modelName, id); err != nil {
			return err
		}
		return dal.events.stage(ctx, tx, modelName, id, "DELETED", actor)
	})
}

func (dal *DAL) Get(ctx context.Context, modelName, id string) (*Record, error) {
	model, ok := dal.Model(modelName)
	if !ok {
		return nil, errNoModel
	}
	record := &Record{ID: id, Model: modelName}
	var payload []byte
	row := dal.DB().QueryRowContext(ctx,
		`SELECT field_values, version, created_at, updated_at FROM dal_record WHERE model = $1 AND record_id = $2`,
		modelName, id)
	if err := row.Scan(&payload, &record.Version, &record.CreatedAt, &record.UpdatedAt); err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return nil, errNoRecord
		}
		return nil, err
	}
	if err := json.Unmarshal(payload, &record.Values); err != nil {
		return nil, err
	}
	return dal.decode(model, record), nil
}

// decode puts every value back into its declared type (provision 4.6) and drops the values of
// deactivated fields from what is returned, without touching what is stored (provision 4.10).
func (dal *DAL) decode(model *Model, record *Record) *Record {
	values := map[string]any{}
	for _, field := range model.Fields {
		if !field.Active {
			continue
		}
		if value, ok := record.Values[field.Name]; ok {
			values[field.Name] = readAs(field, value)
		}
	}
	record.Values = values
	return record
}

// ---------------------------------------------------------------------------
// Filtering, sorting and paging: provision 4.11 and Section 6.

// Filter is one applied condition. The work order requires a filter (provisions 4.11, 6.16, 6.19)
// and a distinguishable malformed-filter answer (provision 6.17) but fixes no filter syntax.
// The syntax chosen here is `filter=<field>:<operator>:<value>`, repeatable. See decision log D-09.
type Filter struct {
	Field    string `json:"field"`
	Operator string `json:"operator"`
	Value    any    `json:"value"`
}

var filterOperators = []string{"eq", "ne", "lt", "lte", "gt", "gte", "contains"}

// SortKey is one element of the sort of provision 6.20.
type SortKey struct {
	Field      string `json:"field"`
	Descending bool   `json:"descending"`
}

func (key SortKey) String() string {
	if key.Descending {
		return "-" + key.Field
	}
	return key.Field
}

// ListQuery is one list request against one data model.
type ListQuery struct {
	Model    string
	Filters  []Filter
	Sort     []SortKey
	PageSize int
	Cursor   *pageCursor
	// Scope narrows the result to the caller's effective scope (provisions 6.21 and 13.12).
	Scope func(*Record) bool
}

// ListResult carries the five members provision 6.7 fixes.
type ListResult struct {
	Items      []*Record
	Next       *pageCursor
	TotalCount int
}

var errInvalidFilter = errors.New("dal: malformed filter")

// ParseFilters reads the filter syntax. A malformed filter is reported as errInvalidFilter, which
// the gateway turns into the 422 INVALID_FILTER of provision 6.16. A well-formed filter that
// matches nothing never reaches here, which is what makes the two distinguishable (provision 6.17).
func ParseFilters(model *Model, raw []string) ([]Filter, error) {
	filters := []Filter{}
	for _, entry := range raw {
		if strings.TrimSpace(entry) == "" {
			return nil, fmt.Errorf("%w: empty", errInvalidFilter)
		}
		parts := strings.SplitN(entry, ":", 3)
		if len(parts) != 3 {
			return nil, fmt.Errorf("%w: expected field:operator:value", errInvalidFilter)
		}
		field := model.activeField(parts[0])
		if field == nil {
			return nil, fmt.Errorf("%w: unknown field", errInvalidFilter)
		}
		if !slices.Contains(filterOperators, parts[1]) {
			return nil, fmt.Errorf("%w: unknown operator", errInvalidFilter)
		}
		if field.Type == FieldJSON {
			return nil, fmt.Errorf("%w: a JSON field cannot be filtered", errInvalidFilter)
		}
		value, code := coerce(ModelField{Name: field.Name, Type: field.Type}, parts[2])
		if code != "" {
			return nil, fmt.Errorf("%w: value is not a %s", errInvalidFilter, field.Type)
		}
		if parts[1] == "contains" && field.Type != FieldText && field.Type != FieldReference {
			return nil, fmt.Errorf("%w: contains needs a text field", errInvalidFilter)
		}
		filters = append(filters, Filter{Field: field.Name, Operator: parts[1], Value: value})
	}
	return filters, nil
}

// ParseSort reads the sort syntax fixed by provision 6.20.
func ParseSort(model *Model, raw string) ([]SortKey, error) {
	if strings.TrimSpace(raw) == "" {
		return nil, nil
	}
	parts := strings.Split(raw, ",")
	if len(parts) > 3 {
		return nil, fmt.Errorf("sort: at most three fields")
	}
	keys := []SortKey{}
	for _, part := range parts {
		name := strings.TrimSpace(part)
		descending := strings.HasPrefix(name, "-")
		name = strings.TrimPrefix(name, "-")
		field := model.activeField(name)
		if field == nil || field.Type == FieldJSON {
			return nil, fmt.Errorf("sort: %q is not a sortable field", name)
		}
		keys = append(keys, SortKey{Field: name, Descending: descending})
	}
	return keys, nil
}

// List reads one page. The order is always fully determined: the caller's sort keys, then the
// record identifier as the final key, so two identical requests against unchanged data return the
// same items in the same order (provisions 6.8 and 6.9) and paging returns each record once
// (provision 6.14) even where the sort keys tie.
func (dal *DAL) List(ctx context.Context, query ListQuery) (*ListResult, error) {
	model, ok := dal.Model(query.Model)
	if !ok {
		return nil, errNoModel
	}
	where := []string{"model = $1"}
	args := []any{query.Model}
	for _, filter := range query.Filters {
		field := model.activeField(filter.Field)
		if field == nil {
			return nil, errInvalidFilter
		}
		args = append(args, filter.Value)
		placeholder := fmt.Sprintf("$%d", len(args))
		expression := jsonAccessor(*field, "field_values")
		cast := sqlCast(*field)
		switch filter.Operator {
		case "eq":
			where = append(where, fmt.Sprintf("%s = %s%s", expression, placeholder, cast))
		case "ne":
			where = append(where, fmt.Sprintf("%s <> %s%s", expression, placeholder, cast))
		case "lt":
			where = append(where, fmt.Sprintf("%s < %s%s", expression, placeholder, cast))
		case "lte":
			where = append(where, fmt.Sprintf("%s <= %s%s", expression, placeholder, cast))
		case "gt":
			where = append(where, fmt.Sprintf("%s > %s%s", expression, placeholder, cast))
		case "gte":
			where = append(where, fmt.Sprintf("%s >= %s%s", expression, placeholder, cast))
		case "contains":
			where = append(where, fmt.Sprintf("strpos(%s, %s) > 0", expression, placeholder))
		default:
			return nil, errInvalidFilter
		}
	}

	orderParts := []string{}
	for _, key := range query.Sort {
		field := model.activeField(key.Field)
		if field == nil {
			return nil, errInvalidFilter
		}
		direction := "ASC"
		if key.Descending {
			direction = "DESC"
		}
		// NULLS LAST in both directions keeps the order total and independent of direction.
		orderParts = append(orderParts, fmt.Sprintf("%s %s NULLS LAST", jsonAccessor(*field, "field_values"), direction))
	}
	orderParts = append(orderParts, "record_id ASC")

	clause := strings.Join(where, " AND ")
	var total int
	if err := dal.DB().QueryRowContext(ctx, `SELECT count(*) FROM dal_record WHERE `+clause, args...).Scan(&total); err != nil {
		return nil, err
	}

	// The cursor is a record identifier. Rows are walked in the fully determined order and the
	// page starts after the cursor's record, so a record is never skipped or repeated.
	statement := fmt.Sprintf(
		`SELECT record_id, field_values, version, created_at, updated_at FROM dal_record WHERE %s ORDER BY %s`,
		clause, strings.Join(orderParts, ", "))
	rows, err := dal.DB().QueryContext(ctx, statement, args...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	result := &ListResult{Items: []*Record{}}
	started := query.Cursor == nil
	matched := 0
	for rows.Next() {
		record := &Record{Model: query.Model}
		var payload []byte
		if err := rows.Scan(&record.ID, &payload, &record.Version, &record.CreatedAt, &record.UpdatedAt); err != nil {
			return nil, err
		}
		if err := json.Unmarshal(payload, &record.Values); err != nil {
			return nil, err
		}
		if query.Scope != nil && !query.Scope(record) {
			continue
		}
		matched++
		if !started {
			if record.ID == query.Cursor.After {
				started = true
			}
			continue
		}
		if len(result.Items) == query.PageSize {
			result.Next = &pageCursor{After: result.Items[len(result.Items)-1].ID}
			break
		}
		result.Items = append(result.Items, dal.decode(model, record))
	}
	if err := rows.Err(); err != nil {
		return nil, err
	}
	if query.Scope != nil {
		// Provision 6.21 removes records from the result, so total_count counts what the caller
		// may see rather than what the model holds.
		total = matched
	}
	if result.Next == nil && len(result.Items) == query.PageSize {
		// A full page that consumed the last row has no next page; provision 13.8 wants null there.
		result.Next = nil
	}
	result.TotalCount = total
	return result, nil
}

// jsonAccessor renders the SQL that reads one declared field out of the stored JSON, cast so that
// ordering and comparison follow the declared type rather than text.
func jsonAccessor(field ModelField, column string) string {
	extract := fmt.Sprintf("(%s->>%s)", column, quoteLiteral(field.Name))
	switch field.Type {
	case FieldInteger:
		return extract + "::bigint"
	case FieldDecimal:
		return extract + "::double precision"
	case FieldBoolean:
		return extract + "::boolean"
	case FieldDate:
		return extract + "::date"
	case FieldDateTime:
		return extract + "::timestamptz"
	default:
		return extract
	}
}

func sqlCast(field ModelField) string {
	switch field.Type {
	case FieldInteger:
		return "::bigint"
	case FieldDecimal:
		return "::double precision"
	case FieldBoolean:
		return "::boolean"
	case FieldDate:
		return "::date"
	case FieldDateTime:
		return "::timestamptz"
	default:
		return ""
	}
}
