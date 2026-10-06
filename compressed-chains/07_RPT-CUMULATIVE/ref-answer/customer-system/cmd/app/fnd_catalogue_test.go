package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestInheritedPublicHelpAndLanguageFallback(t *testing.T) {
	mux := http.NewServeMux()
	registerFND05(sysTestState(t), mux)
	for _, key := range []string{
		"public_request_submission", "anonymous_status_lookup", "staff_triage",
		"reassignment", "bulk_update", "workflow_authoring",
		"report_creation", "branding_publication",
	} {
		w := sysCall(mux, http.MethodGet, "/api/v1/public/help/"+key, "")
		var body map[string]any
		if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != http.StatusOK || body["help_key"] != key || body["language"] != "EN" || body["content"] == "" {
			t.Fatalf("%s: status=%d body=%s err=%v", key, w.Code, w.Body.String(), err)
		}
	}
	w := sysCall(mux, http.MethodGet, "/api/v1/public/help/report_creation?language=VI", "")
	var body map[string]any
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body["language"] != "VI" || body["content_language"] != "EN" || body["content"] != readCatalogue().Help["staff.report.create"]["EN"] {
		t.Fatalf("fallback: status=%d body=%s err=%v", w.Code, w.Body.String(), err)
	}
	w = sysCall(mux, http.MethodGet, "/api/v1/public/help/unknown", "")
	if w.Code != http.StatusNotFound {
		t.Fatalf("unknown help: status=%d body=%s", w.Code, w.Body.String())
	}
}

func TestInheritedVocabularyUsesPreferenceAndCatalogue(t *testing.T) {
	mux := http.NewServeMux()
	registerFND05(sysTestState(t), mux)
	r := httptest.NewRequest(http.MethodGet, "/api/v1/public/vocabularies", nil)
	r.AddCookie(&http.Cookie{Name: "city311_language", Value: "ES"})
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	var body struct {
		Language     string                         `json:"language"`
		Vocabularies map[string][]map[string]string `json:"vocabularies"`
	}
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || w.Code != http.StatusOK || body.Language != "ES" || len(body.Vocabularies) < 8 {
		t.Fatalf("cookie vocabulary: status=%d body=%s err=%v", w.Code, w.Body.String(), err)
	}
	for _, key := range []string{"source_channel", "origin_class", "relationship_type", "reminder_status", "reminder_channel", "language", "custom_field_type", "service_request_status"} {
		if len(body.Vocabularies[key]) == 0 {
			t.Fatalf("inherited vocabulary missing %s", key)
		}
	}
	statuses := body.Vocabularies["service_request_status"]
	if len(statuses) != 8 || statuses[0]["value"] != "DRAFT" || statuses[0]["label"] != readCatalogue().Statuses["DRAFT"]["ES"] || statuses[7]["value"] != "REOPENED" || statuses[7]["label_language"] != "ES" {
		t.Fatalf("status catalogue mismatch: %+v", statuses)
	}
	r = httptest.NewRequest(http.MethodGet, "/api/v1/public/vocabularies?language=VI", nil)
	r.AddCookie(&http.Cookie{Name: "city311_language", Value: "ES"})
	w = httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	if err := json.Unmarshal(w.Body.Bytes(), &body); err != nil || body.Language != "VI" || body.Vocabularies["service_request_status"][7]["label_language"] != "EN" {
		t.Fatalf("query should override cookie: status=%d body=%s err=%v", w.Code, w.Body.String(), err)
	}
}
