package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestCMPAttachmentMetadataAndLivePermission(t *testing.T) {
	s, _ := cmpTestState(t)
	s.cmpConfig = cmpConfig{attachmentPath: t.TempDir(), attachmentMax: 10}
	m := cmpModule{ID: "m", Fields: []map[string]any{{"handle": "files", "type": "FILE", "multi": true, "active": true}}, Permissions: map[string]map[string]any{"service_agent": {"read": true}}}
	s.modules["m"] = m
	s.roles["staff@example.test"] = map[string]bool{"service_agent": true}
	input := map[string]any{"files": []any{map[string]any{"filename": "a.txt", "media_type": "text/plain", "content_base64": "YQ=="}}}
	next, writes, issues := cmpAttachmentPrepare(s, m, input, nil, "staff@example.test")
	if len(issues) != 0 || !cmpAttachmentCommit(s, writes) {
		t.Fatalf("prepare %v", issues)
	}
	meta := next["files"].([]any)[0].(map[string]any)
	if meta["content_base64"] != nil || meta["sensitivity"] != "INTERNAL" {
		t.Fatal(meta)
	}
	id := meta["attachment_id"].(string)
	s.records["m"] = map[string]cmpRecord{"r": {ID: "r", Values: next}}
	call := func() *httptest.ResponseRecorder {
		r := httptest.NewRequest(http.MethodGet, "/api/compose/attachments/"+id, nil)
		r.AddCookie(&http.Cookie{Name: "city311_session", Value: "valid"})
		w := httptest.NewRecorder()
		handleCMPAttachment(s, w, r)
		return w
	}
	if w := call(); w.Code != 200 || !strings.Contains(w.Body.String(), `"body":"YQ=="`) {
		t.Fatalf("download %d %s", w.Code, w.Body)
	}
	m.Permissions = map[string]map[string]any{}
	s.modules["m"] = m
	if w := call(); w.Code != 403 || strings.Contains(w.Body.String(), "YQ==") {
		t.Fatal(w.Code, w.Body)
	}
	retained, _, issues := cmpAttachmentPrepare(s, m, map[string]any{"files": []any{map[string]any{"attachment_id": id}}}, next, "staff@example.test")
	if len(issues) > 0 || len(retained["files"].([]any)) != 1 {
		t.Fatal(issues)
	}
	input["files"] = []any{map[string]any{"filename": "big.txt", "media_type": "text/plain", "content_base64": "MDEyMzQ1Njc4OTA="}}
	_, writes, issues = cmpAttachmentPrepare(s, m, input, nil, "staff@example.test")
	if len(issues) == 0 || len(writes) != 0 {
		t.Fatal("oversize accepted")
	}
	entries, _ := os.ReadDir(s.cmpConfig.attachmentPath)
	if len(entries) != 1 {
		t.Fatal("rejected upload wrote bytes")
	}
	if _, err := os.Stat(filepath.Join(s.cmpConfig.attachmentPath, id)); err != nil {
		t.Fatal(err)
	}
	delete(s.records["m"], "r")
	if w := call(); w.Code != 404 {
		t.Fatal("deleted parent readable")
	}
}
