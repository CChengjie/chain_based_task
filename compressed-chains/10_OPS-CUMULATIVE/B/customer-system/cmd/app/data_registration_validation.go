package main

import (
	"encoding/json"
	"net/mail"
	"strings"
)

// DATA 8.12 orders validation entries by body member position, never map iteration.
func dataRegistrationIssues(raw string, body map[string]json.RawMessage) []map[string]string {
	keys := []string{}
	d := json.NewDecoder(strings.NewReader(raw))
	d.Token()
	for d.More() {
		key, err := d.Token()
		if err != nil {
			break
		}
		var value json.RawMessage
		if d.Decode(&value) != nil {
			break
		}
		if name, ok := key.(string); ok {
			keys = append(keys, name)
		}
	}
	present := map[string]bool{}
	for _, key := range keys {
		present[key] = true
	}
	for _, key := range []string{"email", "login_identifier", "display_name", "password"} {
		if !present[key] {
			keys = append(keys, key)
		}
	}
	issues := []map[string]string{}
	for _, key := range keys {
		if key != "email" && key != "login_identifier" && key != "display_name" && key != "password" {
			continue
		}
		code := ""
		value, ok := readAccountField(body, key)
		if !ok {
			code = "INVALID_FORMAT"
			if _, exists := body[key]; !exists {
				code = "REQUIRED"
			}
		} else {
			switch key {
			case "email":
				normalized := strings.ToLower(strings.TrimSpace(value))
				parsed, err := mail.ParseAddress(normalized)
				if err != nil || parsed.Address != normalized || strings.ContainsAny(normalized, " \t\r\n") {
					code = "INVALID_FORMAT"
				}
			case "login_identifier":
				if !localIdentifier.MatchString(value) {
					code = "INVALID_FORMAT"
				}
			case "password":
				code = passwordValidationCode(value)
			}
		}
		if code != "" {
			issues = append(issues, map[string]string{"field": "/" + key, "code": code})
		}
	}
	return issues
}
