package main

import (
	"math"
	"net/mail"
	"net/url"
	"reflect"
	"regexp"
	"sort"
	"strings"
	"time"
)

func cmpFieldPointer(handle string) string {
	return "/values/" + strings.ReplaceAll(strings.ReplaceAll(handle, "~", "~0"), "/", "~1")
}
func cmpFieldItems(value any) []any {
	if items, ok := value.([]any); ok {
		return items
	}
	return []any{value}
}

// CMP 5.21-5.23,6.1-6.14; compose-api 3.5 fixes the exact min/max/ref_module_id keys.
func cmpFieldErrors(m cmpModule, values map[string]any, existing map[string]any) []map[string]string {
	issues := []map[string]string{}
	known := map[string]bool{}
	for _, field := range m.Fields {
		handle, _ := field["handle"].(string)
		if handle == "" {
			continue
		}
		known[handle] = true
		if field["active"] == false {
			continue
		}
		value, supplied := values[handle]
		if !supplied {
			value = existing[handle]
		}
		pointer := cmpFieldPointer(handle)
		add := func(code string) { issues = append(issues, map[string]string{"field": pointer, "code": code}) }
		if value == nil {
			if field["required"] == true {
				add("REQUIRED")
			}
			continue
		}
		items := cmpFieldItems(value)
		if field["multi"] != true && len(items) > 1 {
			add("TOO_MANY_ITEMS")
			continue
		}
		if field["multi"] == true {
			if _, ok := value.([]any); !ok {
				add("INVALID_FORMAT")
				continue
			}
		}
		if max, ok := field["max_items"].(float64); ok && float64(len(items)) > max {
			add("TOO_MANY_ITEMS")
			continue
		}
		if len(items) == 0 && field["required"] == true {
			add("REQUIRED")
			continue
		}
		typ, _ := field["type"].(string)
		for _, item := range items {
			valid := true
			switch typ {
			case "TEXT", "DATE", "DATETIME", "EMAIL", "URL", "SELECT", "USER", "RECORD":
				_, valid = item.(string)
			case "FILE":
				_, valid = item.(map[string]any)
			case "INTEGER":
				number, ok := item.(float64)
				valid = ok && !math.IsNaN(number) && !math.IsInf(number, 0) && math.Trunc(number) == number
			case "DECIMAL":
				number, ok := item.(float64)
				valid = ok && !math.IsNaN(number) && !math.IsInf(number, 0)
			case "BOOLEAN":
				_, valid = item.(bool)
			default:
				valid = false
			}
			if !valid {
				add("INVALID_FORMAT")
				continue
			}
			if text, ok := item.(string); ok {
				switch typ {
				case "DATE":
					_, err := time.Parse("2006-01-02", text)
					valid = err == nil && regexp.MustCompile(`^[0-9]{4}-[0-9]{2}-[0-9]{2}$`).MatchString(text)
				case "DATETIME":
					_, err := time.Parse(time.RFC3339, text)
					valid = err == nil
				case "EMAIL":
					address, err := mail.ParseAddress(text)
					valid = err == nil && address.Address == text && address.Name == ""
				case "URL":
					parsed, err := url.ParseRequestURI(text)
					valid = err == nil && parsed.Scheme != "" && parsed.Host != ""
				}
				if !valid {
					add("INVALID_FORMAT")
					continue
				}
				if min, ok := field["min_length"].(float64); ok && float64(len([]rune(text))) < min {
					add("TOO_SHORT")
				}
				if max, ok := field["max_length"].(float64); ok && float64(len([]rune(text))) > max {
					add("TOO_LONG")
				}
				if typ == "DATE" || typ == "DATETIME" {
					layout := time.RFC3339
					if typ == "DATE" {
						layout = "2006-01-02"
					}
					valueAt, _ := time.Parse(layout, text)
					if raw, ok := field["min"].(string); ok {
						min, err := time.Parse(layout, raw)
						if err == nil && valueAt.Before(min) {
							add("OUT_OF_RANGE")
						}
					}
					if raw, ok := field["max"].(string); ok {
						max, err := time.Parse(layout, raw)
						if err == nil && valueAt.After(max) {
							add("OUT_OF_RANGE")
						}
					}
				}
				if typ == "SELECT" {
					found, active := false, false
					if options, ok := field["options"].([]any); ok {
						for _, raw := range options {
							option, ok := raw.(map[string]any)
							if ok && option["value"] == text {
								found = true
								active = option["active"] != false
								break
							}
						}
					}
					if !found {
						add("INVALID_VALUE")
					} else if !active {
						add("INACTIVE_VALUE")
					}
				}
			}
			if number, ok := item.(float64); ok {
				if min, ok := field["min"].(float64); ok && number < min {
					add("OUT_OF_RANGE")
				}
				if max, ok := field["max"].(float64); ok && number > max {
					add("OUT_OF_RANGE")
				}
			}
		}
	}
	unknown := []string{}
	for key := range values {
		if !known[key] {
			unknown = append(unknown, key)
		}
	}
	sort.Strings(unknown)
	for _, key := range unknown {
		issues = append(issues, map[string]string{"field": cmpFieldPointer(key), "code": "INVALID_VALUE"})
	}
	return issues
}

// Validate uniqueness and references while holding the same state lock as the
// commit, so concurrent creates cannot both accept the same unique value.
func cmpRecordFieldErrorsLocked(s *state, m cmpModule, values, existing map[string]any, self string) []map[string]string {
	issues := cmpFieldErrors(m, values, existing)
	rank := map[string]int{}
	for index, field := range m.Fields {
		handle, _ := field["handle"].(string)
		pointer := cmpFieldPointer(handle)
		rank[pointer] = index
		if handle == "" || field["active"] == false {
			continue
		}
		value, supplied := values[handle]
		if !supplied {
			value = existing[handle]
		}
		if value == nil {
			continue
		}
		invalid := false
		for _, issue := range issues {
			if issue["field"] == pointer {
				invalid = true
				break
			}
		}
		if invalid {
			continue
		}
		add := func(code string) { issues = append(issues, map[string]string{"field": pointer, "code": code}) }
		typ, _ := field["type"].(string)
		duplicate := false
		for _, item := range cmpFieldItems(value) {
			if typ == "USER" {
				identifier := item.(string)
				found := false
				for key, account := range s.users {
					if identifier == key || identifier == account.ID {
						found = true
						break
					}
				}
				if !found {
					add("INVALID_VALUE")
				}
			}
			if typ == "RECORD" {
				target, _ := field["ref_module_id"].(string)
				if _, ok := s.records[target][item.(string)]; !ok {
					add("INVALID_VALUE")
				}
			}
			if field["unique"] == true {
				for id, record := range s.records[m.ID] {
					if id == self {
						continue
					}
					stored := record.Values[handle]
					if stored == nil {
						continue
					}
					for _, other := range cmpFieldItems(stored) {
						if reflect.DeepEqual(item, other) {
							duplicate = true
						}
					}
				}
			}
		}
		if duplicate {
			add("DUPLICATE")
		}
	}
	sort.SliceStable(issues, func(i, j int) bool {
		left, lok := rank[issues[i]["field"]]
		right, rok := rank[issues[j]["field"]]
		if !lok {
			left = len(m.Fields)
		}
		if !rok {
			right = len(m.Fields)
		}
		return left < right
	})
	return issues
}
