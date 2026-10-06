package main

import (
	"fmt"
	"net/url"
	"strings"
	"unicode/utf8"
)

// Writes and execution use the same origin confinement rule (AUT 8.6).
func autHTTPPathValid(path string) bool {
	u, err := url.Parse(path)
	if err != nil || !strings.HasPrefix(path, "/") || strings.HasPrefix(path, "//") || u.Scheme != "" || u.Host != "" || u.User != nil || u.ForceQuery || u.RawQuery != "" || strings.Contains(path, "?") || strings.Contains(path, "#") || strings.Contains(path, "\\") || strings.Contains(u.Path, "\\") || strings.HasPrefix(u.Path, "//") || utf8.RuneCountInString(path) > 1024 {
		return false
	}
	for _, part := range strings.Split(u.Path, "/") {
		if part == "." || part == ".." {
			return false
		}
	}
	return true
}

func autModuleLocked(s *state, namespace, handle string) (cmpModule, bool) {
	for _, m := range s.modules {
		if m.Handle == handle && s.namespaces[m.NamespaceID].Slug == namespace {
			return m, true
		}
	}
	return cmpModule{}, false
}

// Ignore quoted literal text when checking forbidden schedule record references.
func autRecordExpression(raw any) bool {
	text, ok := raw.(string)
	if !ok {
		return false
	}
	quoted, escaped := false, false
	for i := 0; i < len(text); i++ {
		if quoted {
			if escaped {
				escaped = false
			} else if text[i] == '\\' {
				escaped = true
			} else if text[i] == '"' {
				quoted = false
			}
			continue
		}
		if text[i] == '"' {
			quoted = true
			continue
		}
		if strings.HasPrefix(text[i:], "record.") && (i == 0 || !(text[i-1] >= 'a' && text[i-1] <= 'z' || text[i-1] >= 'A' && text[i-1] <= 'Z' || text[i-1] == '_' || text[i-1] >= '0' && text[i-1] <= '9')) {
			return true
		}
	}
	return false
}

// Caller holds s.mu. All checks precede storage, including partial updates.
func autWriteValidationLocked(s *state, item autWorkflow, actor string, allowUnresolvedDisable bool) (string, string) {
	runAs, active := autRunAsLocked(s, item.RunAs)
	if !active || (runAs != actor && !s.roles[actor]["platform_administrator"]) {
		return "/run_as", "INVALID_VALUE"
	}
	if field := autScheduleError(item.Trigger); field != "" {
		return field, autScheduleValidationCode(item.Trigger, field)
	}
	schedule := item.Trigger.EventType == "schedule.due"
	// SET_FIELD/ASSIGN cannot address a deleted record or a schedule (AUT 8.14).
	if schedule || item.Trigger.EventType == "record.deleted" {
		for i, action := range item.Actions {
			if action["kind"] == "SET_FIELD" || action["kind"] == "ASSIGN" { return fmt.Sprintf("/actions/%d", i), "INVALID_VALUE" }
		}
	}
 if field:=autStaticConditionError(item.Conditions);field!="" { return field,"INVALID_VALUE" }
	var source cmpModule
	if !schedule {
		if item.Trigger.Namespace == "" {
			return "/trigger/namespace", "REQUIRED"
		}
		if item.Trigger.Module == "" {
			return "/trigger/module", "REQUIRED"
		}
		var ok bool
		source, ok = autModuleLocked(s, item.Trigger.Namespace, item.Trigger.Module)
		if !ok && !allowUnresolvedDisable {
			return "/trigger/module", "INVALID_VALUE"
		}
	}
	checkExpression := func(raw any, field string) (string, string) {
		if raw == nil {
			return field, "REQUIRED"
		}
		if text, ok := raw.(string); ok && utf8.RuneCountInString(text) > 2000 {
			return field, "TOO_LONG"
		}
		if !autExpressionSyntax(raw) {
			return field, "INVALID_FORMAT"
		}
		if schedule && autRecordExpression(raw) {
			return field, "INVALID_VALUE"
		}
		return "", ""
	}
	if schedule {
		for i, c := range item.Conditions {
			if autRecordExpression(c["left"]) {
				return fmt.Sprintf("/conditions/%d/left", i), "INVALID_VALUE"
			}
			if list, ok := c["right"].([]any); ok {
				for j, e := range list {
					if autRecordExpression(e) {
						return fmt.Sprintf("/conditions/%d/right/%d", i, j), "INVALID_VALUE"
					}
				}
			} else if autRecordExpression(c["right"]) {
				return fmt.Sprintf("/conditions/%d/right", i), "INVALID_VALUE"
			}
		}
	}
	for i, a := range item.Actions {
		base := fmt.Sprintf("/actions/%d", i)
		kind, ok := a["kind"].(string)
		if !ok || kind == "" {
			if _, present := a["kind"]; !present {
				return base + "/kind", "REQUIRED"
			}
			return base + "/kind", "INVALID_VALUE"
		}
		allowed := map[string]bool{"kind": true}
		switch kind {
		case "HTTP_CALL":
			allowed["path"] = true
			allowed["body"] = true
			path, ok := a["path"].(string)
			if ok && utf8.RuneCountInString(path) > 1024 {
				return base + "/path", "INVALID_FORMAT"
			}
			if !ok {
				if _, present := a["path"]; !present { return base + "/path", "REQUIRED" }
				return base + "/path", "INVALID_VALUE"
			}
			if !autHTTPPathValid(path) { return base + "/path", "INVALID_FORMAT" }
			values, ok := a["body"].(map[string]any)
			if !ok {
				if _, exists := a["body"]; !exists {
					return base + "/body", "REQUIRED"
				}
				return base + "/body", "INVALID_VALUE"
			}
			for field, expr := range values {
				if f, c := checkExpression(expr, base+"/body/"+autPointer(field)); f != "" {
					return f, c
				}
			}
		case "SEND_MAIL":
			allowed["to"] = true
			allowed["subject"] = true
			allowed["body"] = true
			to, ok := a["to"].([]any)
			if !ok {
				if _, present := a["to"]; !present {
					return base + "/to", "REQUIRED"
				}
				return base + "/to", "INVALID_VALUE"
			}
			if len(to) == 0 {
				return base + "/to", "REQUIRED"
			}
			if len(to) > 10 {
				return base + "/to", "TOO_MANY_ITEMS"
			}
			for j, e := range to {
				if f, c := checkExpression(e, fmt.Sprintf("%s/to/%d", base, j)); f != "" {
					return f, c
				}
			}
			for _, key := range []string{"subject", "body"} {
				if f, c := checkExpression(a[key], base+"/"+key); f != "" {
					return f, c
				}
			}
		case "CREATE_RECORD":
			allowed["namespace"] = true
			allowed["module"] = true
			allowed["values"] = true
			namespace, nok := a["namespace"].(string)
			module, mok := a["module"].(string)
			if !nok || namespace == "" {
				return base + "/namespace", "REQUIRED"
			}
			if !mok || module == "" {
				return base + "/module", "REQUIRED"
			}
			target, found := autModuleLocked(s, namespace, module)
			if !found {
				return base + "/module", "INVALID_VALUE"
			}
			values, ok := a["values"].(map[string]any)
			if !ok {
				return base + "/values", "REQUIRED"
			}
			for field, expr := range values {
				found := false
				for _, definition := range target.Fields {
					if definition["handle"] == field {
						found = true
						if definition["active"] == false {
							return base + "/values/" + autPointer(field), "INACTIVE_VALUE"
						}
					}
				}
				if !found {
					return base + "/values/" + autPointer(field), "INVALID_VALUE"
				}
				if f, c := checkExpression(expr, base+"/values/"+autPointer(field)); f != "" {
					return f, c
				}
				for _, definition := range target.Fields {
					if definition["handle"] == field && !autActionTypeCompatible(source, definition, expr) {
						return base + "/values/" + autPointer(field), "INVALID_VALUE"
					}
				}
			}
			for _, definition := range target.Fields {
				field, _ := definition["handle"].(string)
				_, present := values[field]
				if definition["active"] != false && definition["required"] == true && definition["default"] == nil && !present {
					return base + "/values/" + autPointer(field), "REQUIRED"
				}
			}
		case "SET_FIELD", "ASSIGN":
			allowed["field"] = true
			allowed["value"] = true
			if schedule {
				return base + "/kind", "INVALID_VALUE"
			}
			field, ok := a["field"].(string)
			if !ok || field == "" {
				return base + "/field", "REQUIRED"
			}
			found := false
			for _, definition := range source.Fields {
				if definition["handle"] == field {
					found = true
					if definition["active"] == false {
						return base + "/field", "INACTIVE_VALUE"
					}
					if definition["type"] == "FILE" || definition["multi"] == true || definition["multi_value"] == true || definition["multi_valued"] == true {
						return base + "/field", "INVALID_VALUE"
					}
					if kind == "ASSIGN" && (definition["type"] != "USER" || definition["multi"] == true) {
						return base + "/field", "INVALID_VALUE"
					}
				}
			}
			if !found {
				return base + "/field", "INVALID_VALUE"
			}
			if f, c := checkExpression(a["value"], base+"/value"); f != "" {
				return f, c
			}
			for _, definition := range source.Fields {
				if definition["handle"] == field && !autActionTypeCompatible(source, definition, a["value"]) {
					return base + "/value", "INVALID_VALUE"
				}
			}
		default:
			return base + "/kind", "INVALID_VALUE"
		}
		for key := range a {
			if !allowed[key] {
				return base + "/" + autPointer(key), "INVALID_VALUE"
			}
		}
	}
	return "", ""
}
func autPointer(value string) string {
	return strings.ReplaceAll(strings.ReplaceAll(value, "~", "~0"), "/", "~1")
}
