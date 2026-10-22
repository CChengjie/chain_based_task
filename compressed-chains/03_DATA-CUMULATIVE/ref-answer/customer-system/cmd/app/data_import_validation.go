package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/mail"
	"strings"
	"unicode/utf8"
)

type importedResident struct {
	Email, LoginIdentifier, DisplayName, ContactCategory, PreferredLanguage string
	EmailOptOut                                                             bool
}

func dataPointer(key string) string {
	return strings.ReplaceAll(strings.ReplaceAll(key, "~", "~0"), "/", "~1")
}
func dataOrderedObject(raw []byte) (map[string]json.RawMessage, []string, bool) {
	if !utf8.Valid(raw) {
		return nil, nil, false
	}
	dec := json.NewDecoder(bytes.NewReader(raw))
	token, e := dec.Token()
	if e != nil || token != json.Delim('{') {
		return nil, nil, false
	}
	fields := map[string]json.RawMessage{}
	order := []string{}
	for dec.More() {
		token, e = dec.Token()
		key, ok := token.(string)
		if e != nil || !ok {
			return nil, nil, false
		}
		if _, exists := fields[key]; exists {
			return nil, nil, false
		}
		var value json.RawMessage
		if dec.Decode(&value) != nil {
			return nil, nil, false
		}
		fields[key] = value
		order = append(order, key)
	}
	token, e = dec.Token()
	if e != nil || token != json.Delim('}') || dec.Decode(new(any)) != io.EOF {
		return nil, nil, false
	}
	return fields, order, true
}
func decodeResidentImport(body []byte) ([]importedResident, int, *importIssue) {
	return decodeResidentImportState(nil, body)
}
func decodeResidentImportState(state *state, body []byte) ([]importedResident, int, *importIssue) {
	doc, order, ok := dataOrderedObject(body)
	if !ok {
		return nil, 0, &importIssue{"/", "INVALID_FORMAT"}
	}
	for _, key := range order {
		if key != "model" && key != "records" {
			return nil, 0, &importIssue{"/" + dataPointer(key), "INVALID_VALUE"}
		}
	}
	if _, ok := doc["model"]; !ok {
		return nil, 0, &importIssue{"/model", "REQUIRED"}
	}
	if _, ok := doc["records"]; !ok {
		return nil, 0, &importIssue{"/records", "REQUIRED"}
	}
	var model string
	var rawRows []json.RawMessage
	for _, key := range order {
		if key == "model" && (json.Unmarshal(doc[key], &model) != nil || model != "resident_account") {
			return nil, 0, &importIssue{"/model", "INVALID_VALUE"}
		}
		if key == "records" && (json.Unmarshal(doc[key], &rawRows) != nil || rawRows == nil) {
			return nil, 0, &importIssue{"/records", "INVALID_FORMAT"}
		}
	}
	if len(rawRows) > 10000 {
		return nil, len(rawRows), &importIssue{"/records", "TOO_MANY_ITEMS"}
	}
	rows := []importedResident{}
	seenEmails, seenLogins := map[string]bool{}, map[string]bool{}
	existingEmails, existingLogins := map[string]bool{}, map[string]string{}
	if state != nil {
		for email, account := range state.users {
			existingEmails[strings.ToLower(email)] = !state.data.ImportedEmails[strings.ToLower(email)]
			existingLogins[account.LoginIdentifier] = strings.ToLower(email)
		}
	}
	for index, raw := range rawRows {
		fields, order, ok := dataOrderedObject(raw)
		prefix := fmt.Sprintf("/records/%d", index)
		if !ok {
			return nil, len(rawRows), &importIssue{prefix, "INVALID_FORMAT"}
		}
		row := importedResident{PreferredLanguage: "EN"}
		for _, key := range order {
			position := prefix + "/" + dataPointer(key)
			value := fields[key]
			if key == "email_opt_out" {
				if string(value) == "null" || json.Unmarshal(value, &row.EmailOptOut) != nil {
					return nil, len(rawRows), &importIssue{position, "INVALID_FORMAT"}
				}
				continue
			}
			switch key {
			case "email", "login_identifier", "display_name", "contact_category", "preferred_language":
			default:
				return nil, len(rawRows), &importIssue{position, "INVALID_VALUE"}
			}
			var text string
			if json.Unmarshal(value, &text) != nil || strings.TrimSpace(text) == "" {
				return nil, len(rawRows), &importIssue{position, "INVALID_FORMAT"}
			}
			switch key {
			case "email":
				text = strings.ToLower(strings.TrimSpace(text))
				address, e := mail.ParseAddress(text)
				if e != nil || address.Address != text || strings.ContainsAny(text, " \t\r\n") {
					return nil, len(rawRows), &importIssue{position, "INVALID_FORMAT"}
				}
				if state != nil && (existingEmails[text] || seenEmails[text]) {
					return nil, len(rawRows), &importIssue{position, "DUPLICATE"}
				}
				seenEmails[text] = true
				row.Email = text
			case "login_identifier":
				if !localIdentifier.MatchString(text) {
					return nil, len(rawRows), &importIssue{position, "INVALID_FORMAT"}
				}
				text = strings.ToLower(text)
				var email string
				_ = json.Unmarshal(fields["email"], &email)
				email = strings.ToLower(strings.TrimSpace(email))
				if state != nil && (seenLogins[text] || (existingLogins[text] != "" && existingLogins[text] != email)) {
					return nil, len(rawRows), &importIssue{position, "DUPLICATE"}
				}
				seenLogins[text] = true
				row.LoginIdentifier = text
			case "display_name":
				row.DisplayName = text
			case "contact_category":
				if !validContactCategory(text) {
					return nil, len(rawRows), &importIssue{position, "INACTIVE_VALUE"}
				}
				row.ContactCategory = text
			case "preferred_language":
				if text != "EN" && text != "ES" && text != "VI" {
					return nil, len(rawRows), &importIssue{position, "INVALID_VALUE"}
				}
				row.PreferredLanguage = text
			}
		}
		for _, required := range []string{"email", "login_identifier", "display_name", "contact_category"} {
			if _, ok := fields[required]; !ok {
				return nil, len(rawRows), &importIssue{prefix + "/" + required, "REQUIRED"}
			}
		}
		rows = append(rows, row)
	}
	return rows, len(rawRows), nil
}
func validateImportedResidents(s *state, rows []importedResident) *importIssue {
	seenEmails, seenLogins := map[string]bool{}, map[string]bool{}
	existingEmails, existingLogins := map[string]bool{}, map[string]string{}
	for email, account := range s.users {
		existingEmails[strings.ToLower(email)] = !s.data.ImportedEmails[strings.ToLower(email)]
		existingLogins[account.LoginIdentifier] = strings.ToLower(email)
	}
	for index, row := range rows {
		if seenEmails[row.Email] || existingEmails[row.Email] {
			return &importIssue{fmt.Sprintf("/records/%d/email", index), "DUPLICATE"}
		}
		if seenLogins[row.LoginIdentifier] || (existingLogins[row.LoginIdentifier] != "" && existingLogins[row.LoginIdentifier] != row.Email) {
			return &importIssue{fmt.Sprintf("/records/%d/login_identifier", index), "DUPLICATE"}
		}
		seenEmails[row.Email] = true
		seenLogins[row.LoginIdentifier] = true
	}
	return nil
}
