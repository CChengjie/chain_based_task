package app

import (
	_ "embed"
	"encoding/json"
	"fmt"
)

// The City-supplied public translation catalogue is embedded at build time.
//
//go:embed catalogue/translation-catalogue.json
var embeddedCatalogue []byte

const defaultLanguage = "EN"

var supportedLanguages = []string{"EN", "ES", "VI"}

// helpItem pairs a public help key with its catalogue context key.
type helpItem struct {
	HelpKey    string
	ContextKey string
}

// helpItems follows work-order provision 12.4.
var helpItems = []helpItem{
	{HelpKey: "public_request_submission", ContextKey: "public.request.submit"},
	{HelpKey: "anonymous_status_lookup", ContextKey: "public.request.lookup"},
	{HelpKey: "staff_triage", ContextKey: "staff.request.triage"},
	{HelpKey: "reassignment", ContextKey: "staff.request.reassign"},
	{HelpKey: "bulk_update", ContextKey: "staff.request.bulk-update"},
	{HelpKey: "workflow_authoring", ContextKey: "admin.workflow.author"},
	{HelpKey: "report_creation", ContextKey: "staff.report.create"},
	{HelpKey: "branding_publication", ContextKey: "admin.branding.publish"},
}

// Catalogue holds the localised texts owned by the supplied translation catalogue.
type Catalogue struct {
	DefaultLanguage      string                       `json:"default_language"`
	Languages            []string                     `json:"languages"`
	Help                 map[string]map[string]string `json:"help"`
	ServiceRequestStatus map[string]map[string]string `json:"service_request_status"`
}

// LoadCatalogue parses and validates catalogue data.
func LoadCatalogue(data []byte) (*Catalogue, error) {
	catalogue := &Catalogue{}
	if err := json.Unmarshal(data, catalogue); err != nil {
		return nil, fmt.Errorf("translation catalogue: %w", err)
	}
	if catalogue.DefaultLanguage != defaultLanguage {
		return nil, fmt.Errorf("translation catalogue: default language must be %s", defaultLanguage)
	}
	for _, item := range helpItems {
		if catalogue.Help[item.ContextKey][defaultLanguage] == "" {
			return nil, fmt.Errorf("translation catalogue: missing English help for %s", item.ContextKey)
		}
	}
	for _, status := range publicVocabularies[0].Values {
		if catalogue.ServiceRequestStatus[status][defaultLanguage] == "" {
			return nil, fmt.Errorf("translation catalogue: missing English label for %s", status)
		}
	}
	return catalogue, nil
}

// MustEmbeddedCatalogue returns the catalogue compiled into the server.
func MustEmbeddedCatalogue() *Catalogue {
	catalogue, err := LoadCatalogue(embeddedCatalogue)
	if err != nil {
		panic(err)
	}
	return catalogue
}

func supportedLanguage(value string) bool {
	for _, language := range supportedLanguages {
		if value == language {
			return true
		}
	}
	return false
}

// localised returns the text for a language, falling back to English (provision 12.18).
func localised(texts map[string]string, language string) (text, textLanguage string) {
	if value := texts[language]; value != "" {
		return value, language
	}
	return texts[defaultLanguage], defaultLanguage
}

type vocabulary struct {
	Key    string
	Values []string
}

// publicVocabularies follows work-order provision 12.10.
var publicVocabularies = []vocabulary{
	{Key: "service_request_status", Values: []string{"DRAFT", "SUBMITTED", "TRIAGED", "ASSIGNED", "IN_PROGRESS", "RESOLVED", "CLOSED", "REOPENED"}},
	{Key: "source_channel", Values: []string{"PORTAL_ANONYMOUS", "PORTAL_AUTHENTICATED", "STAFF_IN_PERSON", "API"}},
	{Key: "origin_class", Values: []string{"EXTERNAL", "INTERNAL"}},
	{Key: "relationship_type", Values: []string{"PRIMARY_REQUESTER", "AFFECTED_RESIDENT", "PROPERTY_OWNER", "REPORTER", "ORGANISATION_CONTACT"}},
	{Key: "reminder_status", Values: []string{"SCHEDULED", "SNOOZED", "COMPLETED", "CANCELLED"}},
	{Key: "reminder_channel", Values: []string{"EMAIL", "IN_APP"}},
	{Key: "language", Values: []string{"EN", "ES", "VI"}},
	{Key: "custom_field_type", Values: []string{"TEXT", "INTEGER", "DECIMAL", "DATE", "DATETIME", "BOOLEAN", "SINGLE_CHOICE", "MULTI_CHOICE"}},
}
