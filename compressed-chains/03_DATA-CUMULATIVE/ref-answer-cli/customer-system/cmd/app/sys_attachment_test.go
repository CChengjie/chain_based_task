package main

import (
	"bytes"
	"encoding/base64"
	"encoding/json"
	"mime/multipart"
	"net/http"
	"net/http/httptest"
	"net/textproto"
	"strings"
	"testing"
	"time"
)

func attachmentRequest(t *testing.T, name, mediaType string, content []byte, session string) *http.Request {
	t.Helper()
	var body bytes.Buffer
	writer := multipart.NewWriter(&body)
	header := textproto.MIMEHeader{}
	header.Set("Content-Disposition", `form-data; name="file"; filename="`+name+`"`)
	header.Set("Content-Type", mediaType)
	part, err := writer.CreatePart(header)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := part.Write(content); err != nil {
		t.Fatal(err)
	}
	if err := writer.Close(); err != nil {
		t.Fatal(err)
	}
	r := httptest.NewRequest(http.MethodPost, "/api/v1/portal/attachments", &body)
	r.Header.Set("Content-Type", writer.FormDataContentType())
	if session != "" {
		r.Header.Set("X-Session", session)
	}
	return r
}

func attachmentCall(mux *http.ServeMux, r *http.Request) *httptest.ResponseRecorder {
	w := httptest.NewRecorder()
	mux.ServeHTTP(w, r)
	return w
}

func TestSYSAttachmentStageAndDownloadAuthority(t *testing.T) {
	s := sysTestState(t)
	s.users["owner@example.test"] = user{Email: "owner@example.test", Active: true}
	s.users["other@example.test"] = user{Email: "other@example.test", Active: true}
	for token, actor := range map[string]string{"owner-session": "owner@example.test", "other-session": "other@example.test"} {
		s.sessions[token] = actor
		s.sessionTimes[token] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	}
	mux := http.NewServeMux()
	registerSYS05(s, mux)
	data := []byte("City311 attachment")
	staged := attachmentCall(mux, attachmentRequest(t, "report.txt", "text/plain", data, "owner-session"))
	if staged.Code != http.StatusCreated {
		t.Fatalf("stage: %d %s", staged.Code, staged.Body.String())
	}
	var result struct {
		Token   string `json:"attachment_token"`
		ID      string `json:"attachment_id"`
		Name    string `json:"filename"`
		Media   string `json:"media_type"`
		Size    int    `json:"size"`
		Expires string `json:"expires_at"`
	}
	if err := json.Unmarshal(staged.Body.Bytes(), &result); err != nil || result.Token == "" || result.ID == "" || result.Token == result.ID || result.Name != "report.txt" || result.Media != "text/plain" || result.Size != len(data) {
		t.Fatalf("stage result: %s err=%v", staged.Body.String(), err)
	}
	if expiry, err := time.Parse(time.RFC3339, result.Expires); err != nil || expiry.Before(time.Now().Add(59*time.Minute)) {
		t.Fatalf("expiry %q: %v", result.Expires, err)
	}
	read := func(id, session string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, "/api/v1/attachments/"+id, nil)
		if session != "" {
			r.Header.Set("X-Session", session)
		}
		return attachmentCall(mux, r)
	}
	if w := read(result.ID, ""); w.Code != 401 {
		t.Fatalf("anonymous read: %d %s", w.Code, w.Body.String())
	}
	if w := read(result.ID, "other-session"); w.Code != 403 {
		t.Fatalf("other read: %d %s", w.Code, w.Body.String())
	}
	if w := read("missing", "owner-session"); w.Code != 404 {
		t.Fatalf("missing read: %d %s", w.Code, w.Body.String())
	}
	if w := read(result.Token, "owner-session"); w.Code != 404 {
		t.Fatalf("token as id: %d %s", w.Code, w.Body.String())
	}
	owner := read(result.ID, "owner-session")
	if owner.Code != 200 || !strings.Contains(owner.Body.String(), base64.StdEncoding.EncodeToString(data)) || !strings.Contains(owner.Body.String(), `"body_encoding":"base64"`) {
		t.Fatalf("owner read: %d %s", owner.Code, owner.Body.String())
	}
	delete(s.sessions, "owner-session")
	if w := read(result.ID, "owner-session"); w.Code != 401 {
		t.Fatalf("revoked read: %d %s", w.Code, w.Body.String())
	}
	anon := attachmentCall(mux, attachmentRequest(t, "public.txt", "text/plain", data, ""))
	if anon.Code != 201 {
		t.Fatalf("anonymous stage: %d %s", anon.Code, anon.Body.String())
	}
	if err := json.Unmarshal(anon.Body.Bytes(), &result); err != nil {
		t.Fatal(err)
	}
	if w := read(result.ID, "other-session"); w.Code != 401 {
		t.Fatalf("anonymous-staged download: %d %s", w.Code, w.Body.String())
	}
}

func TestSYSAttachmentRejectsInvalidFilesAndLegacyOverwrite(t *testing.T) {
	s := sysTestState(t)
	s.users["owner@example.test"] = user{Email: "owner@example.test", Active: true}
	s.sessions["owner-session"] = "owner@example.test"
	s.sessionTimes["owner-session"] = sessionLifetime{CreatedAt: time.Now(), LastUsed: time.Now()}
	mux := http.NewServeMux()
	registerSYS05(s, mux)
	for _, tc := range []struct {
		name, mediaType string
		data            []byte
	}{
		{"bad.exe", "application/octet-stream", []byte("x")},
		{strings.Repeat("a", 121), "text/plain", []byte("x")},
		{"too-big.txt", "text/plain", bytes.Repeat([]byte("x"), attachmentMaxBytes+1)},
	} {
		w := attachmentCall(mux, attachmentRequest(t, tc.name, tc.mediaType, tc.data, "owner-session"))
		if w.Code != 422 || !strings.Contains(w.Body.String(), `"error":"VALIDATION_ERROR"`) || len(s.attachments) != 0 {
			t.Fatalf("invalid stage %q: %d %s", tc.name, w.Code, w.Body.String())
		}
	}
	legacyBody := `{"id":"legacy-1","name":"legacy.txt","owner":"owner@example.test","media_type":"text/plain","content_base64":"eA=="}`
	if w := sysCall(mux, http.MethodPost, "/api/v1/system/attachments", legacyBody); w.Code != 401 {
		t.Fatalf("anonymous legacy write: %d %s", w.Code, w.Body.String())
	}
	write := func(body string) *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodPost, "/api/v1/system/attachments", strings.NewReader(body))
		r.Header.Set("X-Session", "owner-session")
		return attachmentCall(mux, r)
	}
	if w := write(strings.Replace(legacyBody, "owner@example.test", "other@example.test", 1)); w.Code != 403 {
		t.Fatalf("forged owner: %d %s", w.Code, w.Body.String())
	}
	if w := write(legacyBody); w.Code != 201 {
		t.Fatalf("legacy create: %d %s", w.Code, w.Body.String())
	}
	if w := write(strings.Replace(legacyBody, "eA==", "eQ==", 1)); w.Code != 409 || s.attachments["legacy-1"].ContentBase64 != "eA==" {
		t.Fatalf("legacy overwrite: %d %s", w.Code, w.Body.String())
	}
}
