package app

// Field-type handling for the data-access layer: provisions 4.6, 4.7 and 4.8.

import (
	"encoding/json"
	"fmt"
	"math"
	"strconv"
	"strings"
	"time"
)

// coerce reads a supplied value as the declared type (provision 4.6) and returns the storage form,
// or a validation code from provision 8.7 where the value is not valid for the type (provision 4.7).
func coerce(field ModelField, value any) (any, string) {
	if value == nil {
		if field.Required {
			return nil, "REQUIRED"
		}
		return nil, ""
	}
	switch field.Type {
	case FieldText, FieldReference:
		text, ok := value.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		if field.Required && strings.TrimSpace(text) == "" {
			return nil, "REQUIRED"
		}
		if field.Type == FieldReference && strings.TrimSpace(text) == "" {
			return nil, "INVALID_VALUE"
		}
		return text, ""
	case FieldInteger:
		switch typed := value.(type) {
		case json.Number:
			number, err := typed.Int64()
			if err != nil {
				return nil, "INVALID_FORMAT"
			}
			return number, ""
		case float64:
			if typed != math.Trunc(typed) {
				return nil, "INVALID_FORMAT"
			}
			return int64(typed), ""
		case int64:
			return typed, ""
		case int:
			return int64(typed), ""
		case string:
			number, err := strconv.ParseInt(typed, 10, 64)
			if err != nil {
				return nil, "INVALID_FORMAT"
			}
			return number, ""
		}
		return nil, "INVALID_FORMAT"
	case FieldDecimal:
		switch typed := value.(type) {
		case json.Number:
			number, err := typed.Float64()
			if err != nil {
				return nil, "INVALID_FORMAT"
			}
			return number, ""
		case float64:
			return typed, ""
		case int64:
			return float64(typed), ""
		case int:
			return float64(typed), ""
		case string:
			number, err := strconv.ParseFloat(typed, 64)
			if err != nil {
				return nil, "INVALID_FORMAT"
			}
			return number, ""
		}
		return nil, "INVALID_FORMAT"
	case FieldBoolean:
		switch typed := value.(type) {
		case bool:
			return typed, ""
		case string:
			parsed, err := strconv.ParseBool(typed)
			if err != nil {
				return nil, "INVALID_FORMAT"
			}
			return parsed, ""
		}
		return nil, "INVALID_FORMAT"
	case FieldDate:
		text, ok := value.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		parsed, err := time.Parse("2006-01-02", text)
		if err != nil {
			return nil, "INVALID_FORMAT"
		}
		return parsed.Format("2006-01-02"), ""
	case FieldDateTime:
		text, ok := value.(string)
		if !ok {
			return nil, "INVALID_FORMAT"
		}
		parsed, err := time.Parse(time.RFC3339, text)
		if err != nil {
			return nil, "INVALID_FORMAT"
		}
		return parsed.UTC().Format(time.RFC3339), ""
	case FieldJSON:
		if _, err := json.Marshal(value); err != nil {
			return nil, "INVALID_FORMAT"
		}
		return value, ""
	}
	return nil, "INVALID_VALUE"
}

// readAs returns a stored value as its declared type (provision 4.6). Storage is JSON, so an
// INTEGER comes back from the database as a float and is put back into its declared shape here.
func readAs(field ModelField, value any) any {
	if value == nil {
		return nil
	}
	switch field.Type {
	case FieldInteger:
		switch typed := value.(type) {
		case float64:
			return int64(typed)
		case json.Number:
			number, err := typed.Int64()
			if err == nil {
				return number
			}
		case int64:
			return typed
		}
	case FieldDecimal:
		switch typed := value.(type) {
		case json.Number:
			number, err := typed.Float64()
			if err == nil {
				return number
			}
		case float64:
			return typed
		}
	}
	return value
}

// validateRecord applies provisions 4.4, 4.7 and 4.8 to one supplied record. The returned field
// errors follow provisions 8.9 to 8.12: a JSON Pointer rooted at the request body, a code from
// provision 8.7, in the order the fields appear in the model declaration.
//
// The work order does not say what to do with a supplied name that is not a declared field; this
// implementation rejects it with INVALID_VALUE. See decision log D-07.
func validateRecord(model *Model, supplied map[string]any, pointerPrefix string) (map[string]any, []fieldError) {
	values := map[string]any{}
	errors := []fieldError{}
	for _, field := range model.Fields {
		if !field.Active {
			continue
		}
		raw, present := supplied[field.Name]
		if !present {
			if field.Required {
				errors = append(errors, fieldError{Field: pointerPrefix + "/" + field.Name, Code: "REQUIRED"})
			}
			continue
		}
		stored, code := coerce(field, raw)
		if code != "" {
			errors = append(errors, fieldError{Field: pointerPrefix + "/" + field.Name, Code: code})
			continue
		}
		if stored != nil {
			values[field.Name] = stored
		}
	}
	for name := range supplied {
		field := model.field(name)
		if field == nil {
			errors = append(errors, fieldError{Field: pointerPrefix + "/" + name, Code: "INVALID_VALUE"})
			continue
		}
		if !field.Active {
			errors = append(errors, fieldError{Field: pointerPrefix + "/" + name, Code: "INACTIVE_VALUE"})
		}
	}
	// Provision 8.12 asks for request-body order. A JSON object has no order once decoded, so the
	// model's declared field order is used, with unknown names after it. See decision log D-08.
	orderOf := func(entry fieldError) int {
		name := strings.TrimPrefix(entry.Field, pointerPrefix+"/")
		for index, field := range model.Fields {
			if field.Name == name {
				return index
			}
		}
		return len(model.Fields)
	}
	stableSortFieldErrors(errors, orderOf)
	return values, errors
}

func stableSortFieldErrors(errors []fieldError, order func(fieldError) int) {
	for i := 1; i < len(errors); i++ {
		for j := i; j > 0 && order(errors[j]) < order(errors[j-1]); j-- {
			errors[j], errors[j-1] = errors[j-1], errors[j]
		}
	}
}

func describeType(field ModelField) string { return fmt.Sprintf("%s", field.Type) }
