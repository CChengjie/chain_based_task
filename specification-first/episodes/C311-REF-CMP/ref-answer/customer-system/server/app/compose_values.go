package app

// Field validation (CMP Section 6) and the record list's filter form (CMP 10.3-10.17, IB 7.1-7.11).

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"math"
	"net/mail"
	"net/url"
	"slices"
	"sort"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

// attachmentInput is the inline base64 FILE-field form fixed by the Compose interface annex.
type attachmentInput struct {
	AttachmentID  string `json:"attachment_id"`
	Filename      string `json:"filename"`
	MediaType     string `json:"media_type"`
	Sensitivity   string `json:"sensitivity"`
	ContentBase64 string `json:"content_base64"`
	decoded       []byte
}

type validationContext struct {
	ctx        context.Context
	server     *service
	module     *ComposeModule
	recordID   string // empty on create
	fileInputs map[string][]attachmentInput
	existing   map[string]any
}

func pointerFor(handle string) string { return "/values/" + handle }

// validateComposeValues applies the active schema of the module (CMP 6.1) to the supplied values.
// Entries follow the field order of the module (CMP 6.13). Nothing is stored here (CMP 6.11).
func (vc *validationContext) validate(fields []ComposeField, supplied map[string]json.RawMessage, merged bool) (map[string]any, []fieldError) {
	values := map[string]any{}
	failures := []fieldError{}
	vc.fileInputs = map[string][]attachmentInput{}
	for _, field := range fields {
		if !field.Active {
			// CMP 5.13: a deactivated field takes no part in creation or update. A supplied value
			// is ignored, and a stored one is kept by the caller.
			continue
		}
		raw, present := supplied[field.Handle]
		if !present || string(raw) == "null" {
			if merged {
				if existing, ok := vc.existing[field.Handle]; ok && existing != nil {
					values[field.Handle] = existing
					continue
				}
			}
			if field.Default != nil && !merged {
				values[field.Handle] = field.Default
				continue
			}
			if field.Required {
				failures = append(failures, fieldError{Field: pointerFor(field.Handle), Code: "REQUIRED"})
			}
			continue
		}
		value, code := vc.checkField(field, raw)
		if code != "" {
			failures = append(failures, fieldError{Field: pointerFor(field.Handle), Code: code})
			continue
		}
		if value != nil {
			values[field.Handle] = value
		}
	}
	for name := range supplied {
		if !slices.ContainsFunc(fields, func(field ComposeField) bool { return field.Handle == name }) {
			failures = append(failures, fieldError{Field: pointerFor(name), Code: "INVALID_VALUE"})
		}
	}
	// Unknown names follow the declared fields, in name order, so the listing is deterministic.
	order := func(entry fieldError) (int, string) {
		name := strings.TrimPrefix(entry.Field, "/values/")
		for index, field := range fields {
			if field.Handle == name {
				return index, name
			}
		}
		return len(fields), name
	}
	sort.SliceStable(failures, func(i, j int) bool {
		a, an := order(failures[i])
		b, bn := order(failures[j])
		if a != b {
			return a < b
		}
		return an < bn
	})
	return values, failures
}

// checkField validates one supplied value. Multi-valued fields take a JSON array.
func (vc *validationContext) checkField(field ComposeField, raw json.RawMessage) (any, string) {
	if field.Type == "FILE" {
		return vc.checkFiles(field, raw)
	}
	var items []json.RawMessage
	isArray := len(raw) > 0 && raw[0] == '['
	if isArray {
		if err := json.Unmarshal(raw, &items); err != nil {
			return nil, "INVALID_FORMAT"
		}
		if !field.Multi && len(items) > 1 {
			return nil, "TOO_MANY_ITEMS" // CMP 6.8
		}
		if !field.Multi && len(items) == 1 {
			// A one-element array for a single-valued field is read as its element. See D-09.
			raw, isArray = items[0], false
		}
	}
	if field.Multi {
		if !isArray {
			items = []json.RawMessage{raw}
		}
		out := []any{}
		for _, item := range items {
			value, code := vc.checkScalar(field, item)
			if code != "" {
				return nil, code
			}
			out = append(out, value)
		}
		if field.Required && len(out) == 0 {
			return nil, "REQUIRED"
		}
		return out, vc.checkUnique(field, out)
	}
	value, code := vc.checkScalar(field, raw)
	if code != "" {
		return nil, code
	}
	return value, vc.checkUnique(field, value)
}

func (vc *validationContext) checkScalar(field ComposeField, raw json.RawMessage) (any, string) {
	var decoded any
	decoder := json.NewDecoder(strings.NewReader(string(raw)))
	decoder.UseNumber()
	if err := decoder.Decode(&decoded); err != nil {
		return nil, "INVALID_FORMAT"
	}
	switch field.Type {
	case "TEXT", "EMAIL", "URL":
		text, ok := decoded.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		length := utf8.RuneCountInString(text)
		if field.Type == "TEXT" {
			// The catalogue's "1 to N characters" notes have no code in Section 6; the accepted
			// system's stable list has TOO_SHORT and TOO_LONG.
			if field.MinLength != nil && length < *field.MinLength {
				if length == 0 && field.Required {
					return nil, "REQUIRED"
				}
				return nil, "TOO_SHORT"
			}
			if field.MaxLength != nil && length > *field.MaxLength {
				return nil, "TOO_LONG"
			}
			return text, ""
		}
		if field.Type == "EMAIL" {
			address, err := mail.ParseAddress(text)
			if err != nil || address.Address != text || !strings.Contains(text, "@") {
				return nil, "INVALID_FORMAT"
			}
			return text, ""
		}
		parsed, err := url.Parse(text)
		if err != nil || (parsed.Scheme != "http" && parsed.Scheme != "https") || parsed.Host == "" {
			return nil, "INVALID_FORMAT"
		}
		return text, ""
	case "INTEGER", "DECIMAL":
		number, ok := decoded.(json.Number)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		value, err := number.Float64()
		if err != nil || math.IsInf(value, 0) {
			return nil, "INVALID_FORMAT"
		}
		if field.Type == "INTEGER" {
			if _, err := number.Int64(); err != nil {
				return nil, "INVALID_FORMAT"
			}
		}
		if (field.Min != nil && value < *field.Min) || (field.Max != nil && value > *field.Max) {
			return nil, "OUT_OF_RANGE" // CMP 6.4
		}
		if field.Type == "INTEGER" {
			integer, _ := number.Int64()
			return integer, ""
		}
		return value, ""
	case "BOOLEAN":
		value, ok := decoded.(bool)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		return value, ""
	case "DATE", "DATETIME":
		text, ok := decoded.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		layout := time.RFC3339
		if field.Type == "DATE" {
			layout = "2006-01-02"
		}
		parsed, err := time.Parse(layout, text)
		if err != nil {
			return nil, "INVALID_FORMAT"
		}
		if field.Type == "DATETIME" {
			return parsed.UTC().Format(time.RFC3339), ""
		}
		return parsed.Format("2006-01-02"), ""
	case "SELECT":
		text, ok := decoded.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		for _, option := range field.Options {
			if option.Value == text {
				if !option.Active {
					return nil, "INACTIVE_VALUE" // CMP 6.6
				}
				return text, ""
			}
		}
		return nil, "INVALID_VALUE" // CMP 6.5
	case "USER":
		text, ok := decoded.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		found := false
		_ = vc.server.city.Read(vc.ctx, func(state *CityState) error { _, found = state.Accounts[text]; return nil })
		if !found {
			return nil, "INVALID_VALUE" // CMP 6.10
		}
		return text, ""
	case "RECORD":
		text, ok := decoded.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		if _, err := vc.server.compose.Record(vc.ctx, vc.server.compose.db, field.RefModule, text, false); err != nil {
			return nil, "INVALID_VALUE" // CMP 6.9
		}
		return text, ""
	}
	return nil, "INVALID_VALUE"
}

// checkFiles validates a FILE field's attachments (CMP 13.5-13.9). Each element is either a new
// attachment supplied inline or an existing attachment kept by identifier.
func (vc *validationContext) checkFiles(field ComposeField, raw json.RawMessage) (any, string) {
	var inputs []attachmentInput
	if err := json.Unmarshal(raw, &inputs); err != nil {
		var single attachmentInput
		if err := json.Unmarshal(raw, &single); err != nil {
			return nil, "INVALID_FORMAT"
		}
		inputs = []attachmentInput{single}
	}
	limit := field.MaxItems
	if limit == 0 || limit > 5 {
		limit = 5 // CMP 13.7
	}
	if !field.Multi {
		limit = 1
	}
	if len(inputs) > limit {
		return nil, "TOO_MANY_ITEMS"
	}
	kept := []any{}
	for index := range inputs {
		input := &inputs[index]
		if input.AttachmentID != "" {
			var owner string
			err := vc.server.compose.db.QueryRowContext(vc.ctx,
				`SELECT record_id FROM compose_attachment WHERE attachment_id = $1 AND field_handle = $2 AND NOT detached`,
				input.AttachmentID, field.Handle).Scan(&owner)
			if err != nil || owner != vc.recordID {
				return nil, "INVALID_VALUE"
			}
			kept = append(kept, input.AttachmentID)
			continue
		}
		length := utf8.RuneCountInString(input.Filename)
		if length < 1 || length > 120 || strings.ContainsAny(input.Filename, "/\\\x00") {
			return nil, "INVALID_FORMAT" // CMP 13.8
		}
		if !slices.Contains(attachmentMediaTypes, input.MediaType) {
			return nil, "INVALID_VALUE" // CMP 13.9
		}
		if input.Sensitivity == "" {
			input.Sensitivity = "INTERNAL"
		}
		if !slices.Contains(sensitivities, input.Sensitivity) {
			return nil, "INVALID_VALUE"
		}
		body, err := base64.StdEncoding.DecodeString(input.ContentBase64)
		if err != nil {
			return nil, "INVALID_FORMAT"
		}
		if int64(len(body)) > vc.server.config.AttachmentMaxBytes {
			return nil, "OUT_OF_RANGE" // CMP 13.6
		}
		input.decoded = body
		kept = append(kept, "pending:"+strconv.Itoa(index))
	}
	vc.fileInputs[field.Handle] = inputs
	return kept, ""
}

// checkUnique applies CMP 6.7 against the stored records of the module.
func (vc *validationContext) checkUnique(field ComposeField, value any) string {
	if !field.Unique || value == nil {
		return ""
	}
	records, err := vc.server.compose.Records(vc.ctx, vc.module.ModuleID)
	if err != nil {
		return ""
	}
	want := normalisedUnique(field, value)
	for _, record := range records {
		if record.RecordID == vc.recordID {
			continue
		}
		if stored, ok := record.Values[field.Handle]; ok && normalisedUnique(field, stored) == want {
			return "DUPLICATE"
		}
	}
	return ""
}

func normalisedUnique(field ComposeField, value any) string {
	text := fmt.Sprint(value)
	if field.Type == "EMAIL" {
		return strings.ToLower(text)
	}
	return text
}

// ---------------------------------------------------------------------------
// Filters: IB 7.1-7.11 as CMP 10.13 and 10.14 read them for record lists.

type appliedFilter struct {
	Field string `json:"field"`
	Op    string `json:"op"`
	Value any    `json:"value"`
	kind  string
	multi bool
}

var filterOps = []string{"eq", "ne", "lt", "le", "gt", "ge", "in", "present"}

// filterKind is the value type CMP 10.13 gives a field.
func filterKind(field ComposeField) string {
	switch field.Type {
	case "DATE", "DATETIME":
		return "instant"
	case "INTEGER", "DECIMAL":
		return "numeric"
	case "BOOLEAN":
		return "boolean"
	case "FILE":
		return "file"
	}
	return "text"
}

// splitFilterValues applies the escape rule of IB 7.4.
func splitFilterValues(value string, split bool) ([]string, bool) {
	out := []string{}
	var current strings.Builder
	for index := 0; index < len(value); index++ {
		char := value[index]
		if char == '\\' {
			if index+1 >= len(value) {
				return nil, false
			}
			next := value[index+1]
			if next != ',' && next != '\\' {
				return nil, false
			}
			current.WriteByte(next)
			index++
			continue
		}
		if char == ',' {
			if !split {
				return nil, false
			}
			out = append(out, current.String())
			current.Reset()
			continue
		}
		current.WriteByte(char)
	}
	return append(out, current.String()), true
}

func readFilterValue(field ComposeField, raw string) (any, bool) {
	switch filterKind(field) {
	case "numeric":
		number, err := strconv.ParseFloat(raw, 64)
		if err != nil || math.IsInf(number, 0) || math.IsNaN(number) {
			return nil, false
		}
		if field.Type == "INTEGER" && number == math.Trunc(number) {
			return int64(number), true
		}
		return number, true
	case "instant":
		if field.Type == "DATE" {
			parsed, err := time.Parse("2006-01-02", raw)
			return parsed.Format("2006-01-02"), err == nil
		}
		parsed, err := time.Parse(time.RFC3339, raw)
		return parsed.UTC().Format(time.RFC3339), err == nil
	case "boolean":
		value, err := strconv.ParseBool(raw)
		return value, err == nil && (raw == "true" || raw == "false")
	}
	return raw, true
}

// parseRecordFilters returns the applied filters, or the zero-based position of the first failing
// one (IB 7.9).
func parseRecordFilters(fields []ComposeField, raw []string) ([]appliedFilter, int) {
	out := []appliedFilter{}
	for position, entry := range raw {
		parts := strings.SplitN(entry, ":", 3)
		if len(parts) != 3 {
			return nil, position
		}
		var field *ComposeField
		for index := range fields {
			if fields[index].Handle == parts[0] && fields[index].Active {
				field = &fields[index]
			}
		}
		if field == nil || !slices.Contains(filterOps, parts[1]) {
			return nil, position // CMP 10.5, IB 7.8
		}
		op, kind := parts[1], filterKind(*field)
		if kind == "file" && op != "present" {
			return nil, position // CMP 10.14
		}
		if (op == "lt" || op == "le" || op == "gt" || op == "ge") && kind != "numeric" && kind != "instant" {
			return nil, position // IB 7.7
		}
		filter := appliedFilter{Field: field.Handle, Op: op, kind: kind, multi: field.Multi}
		switch op {
		case "present":
			if parts[2] != "true" && parts[2] != "false" {
				return nil, position
			}
			filter.Value = parts[2] == "true"
		case "in":
			pieces, ok := splitFilterValues(parts[2], true)
			if !ok {
				return nil, position
			}
			values := []any{}
			for _, piece := range pieces {
				value, ok := readFilterValue(*field, piece)
				if !ok {
					return nil, position
				}
				values = append(values, value)
			}
			filter.Value = values
		default:
			pieces, ok := splitFilterValues(parts[2], false)
			if !ok {
				return nil, position
			}
			value, ok := readFilterValue(*field, pieces[0])
			if !ok {
				return nil, position
			}
			filter.Value = value
		}
		out = append(out, filter)
	}
	return out, -1
}

func compareFilterValues(kind string, stored, wanted any) (int, bool) {
	switch kind {
	case "numeric":
		a, ok1 := toFloat(stored)
		b, ok2 := toFloat(wanted)
		if !ok1 || !ok2 {
			return 0, false
		}
		switch {
		case a < b:
			return -1, true
		case a > b:
			return 1, true
		}
		return 0, true
	case "instant":
		a, ok1 := toInstant(stored)
		b, ok2 := toInstant(wanted)
		if !ok1 || !ok2 {
			return 0, false
		}
		return a.Compare(b), true
	case "boolean":
		a, ok1 := stored.(bool)
		b, ok2 := wanted.(bool)
		if !ok1 || !ok2 {
			return 0, false
		}
		if a == b {
			return 0, true
		}
		if !a {
			return -1, true
		}
		return 1, true
	}
	return strings.Compare(fmt.Sprint(stored), fmt.Sprint(wanted)), true
}

func toFloat(value any) (float64, bool) {
	switch typed := value.(type) {
	case float64:
		return typed, true
	case int64:
		return float64(typed), true
	case json.Number:
		number, err := typed.Float64()
		return number, err == nil
	}
	return 0, false
}

func toInstant(value any) (time.Time, bool) {
	text, ok := value.(string)
	if !ok {
		return time.Time{}, false
	}
	if parsed, err := time.Parse(time.RFC3339, text); err == nil {
		return parsed, true
	}
	parsed, err := time.Parse("2006-01-02", text)
	return parsed, err == nil
}

func (filter appliedFilter) matches(values map[string]any) bool {
	stored, present := values[filter.Field]
	if stored != nil {
		if list, ok := stored.([]any); ok && len(list) == 0 {
			present = false
		}
	}
	present = present && stored != nil
	if filter.Op == "present" {
		return present == filter.Value.(bool)
	}
	if !present {
		return filter.Op == "ne"
	}
	candidates := []any{stored}
	if list, ok := stored.([]any); ok {
		candidates = list
	}
	test := func(candidate any) bool {
		switch filter.Op {
		case "in":
			for _, wanted := range filter.Value.([]any) {
				if result, ok := compareFilterValues(filter.kind, candidate, wanted); ok && result == 0 {
					return true
				}
			}
			return false
		}
		result, ok := compareFilterValues(filter.kind, candidate, filter.Value)
		if !ok {
			return false
		}
		switch filter.Op {
		case "eq":
			return result == 0
		case "ne":
			return result != 0
		case "lt":
			return result < 0
		case "le":
			return result <= 0
		case "gt":
			return result > 0
		case "ge":
			return result >= 0
		}
		return false
	}
	if filter.Op == "ne" {
		// Not equal holds when no value of a multi-valued field equals the operand.
		for _, candidate := range candidates {
			if !test(candidate) {
				return false
			}
		}
		return true
	}
	for _, candidate := range candidates {
		if test(candidate) {
			return true
		}
	}
	return false
}

// parseRecordSort applies CMP 10.8, 10.9 and 10.16.
func parseRecordSort(fields []ComposeField, raw string) ([]SortKey, bool) {
	if strings.TrimSpace(raw) == "" {
		return nil, true
	}
	parts := strings.Split(raw, ",")
	if len(parts) > 3 {
		return nil, false
	}
	keys := []SortKey{}
	for _, part := range parts {
		descending := strings.HasPrefix(part, "-")
		name := strings.TrimPrefix(part, "-")
		ok := false
		for _, field := range fields {
			if field.Handle == name && field.Active && field.Type != "FILE" {
				ok = true
			}
		}
		if !ok {
			return nil, false
		}
		keys = append(keys, SortKey{Field: name, Descending: descending})
	}
	return keys, true
}

func sortRecords(records []*ComposeRecord, fields []ComposeField, keys []SortKey) {
	kinds := map[string]string{}
	for _, field := range fields {
		kinds[field.Handle] = filterKind(field)
	}
	sort.SliceStable(records, func(i, j int) bool {
		for _, key := range keys {
			a, aok := records[i].Values[key.Field]
			b, bok := records[j].Values[key.Field]
			if !aok || a == nil || !bok || b == nil {
				if (aok && a != nil) == (bok && b != nil) {
					continue
				}
				return aok && a != nil // missing values last in both directions
			}
			result, _ := compareFilterValues(kinds[key.Field], a, b)
			if kinds[key.Field] == "text" {
				result = strings.Compare(fmt.Sprint(a), fmt.Sprint(b))
			}
			if result == 0 {
				continue
			}
			if key.Descending {
				return result > 0
			}
			return result < 0
		}
		return records[i].RecordID < records[j].RecordID // CMP 10.10
	})
}
