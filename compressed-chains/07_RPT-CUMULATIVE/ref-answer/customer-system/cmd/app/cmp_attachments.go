package main

import (
	"crypto/rand"
	"encoding/base64"
	"encoding/hex"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"
)

type cmpAttachmentWrite struct {
	id    string
	bytes []byte
}

func cmpAttachmentPrepare(s *state, m cmpModule, values, existing map[string]any, actor string) (map[string]any, []cmpAttachmentWrite, []map[string]string) {
	next := map[string]any{}
	for k, v := range values {
		next[k] = v
	}
	writes := []cmpAttachmentWrite{}
	issues := []map[string]string{}
	for _, f := range m.Fields {
		if f["type"] != "FILE" || f["active"] == false {
			continue
		}
		h, _ := f["handle"].(string)
		raw, provided := values[h]
		if !provided {
			continue
		}
		add := func(code string) {
			issues = append(issues, map[string]string{"field": cmpFieldPointer(h), "code": code})
		}
		items, ok := raw.([]any)
		if !ok {
			add("INVALID_FORMAT")
			continue
		}
		if len(items) > 5 {
			add("TOO_MANY_ITEMS")
			continue
		}
		metadata := []any{}
		for _, rawItem := range items {
			item, ok := rawItem.(map[string]any)
			if !ok {
				add("INVALID_FORMAT")
				continue
			}
			if id, ok := item["attachment_id"].(string); ok {
				found := false
				if len(item) != 1 {
					add("INVALID_FORMAT")
					continue
				}
				for _, old := range cmpFieldItems(existing[h]) {
					if meta, ok := old.(map[string]any); ok && meta["attachment_id"] == id {
						metadata = append(metadata, meta)
						found = true
						break
					}
				}
				if !found {
					add("INVALID_VALUE")
				}
				continue
			}
			unknown := false
			for k := range item {
				if k != "filename" && k != "media_type" && k != "sensitivity" && k != "content_base64" {
					unknown = true
				}
			}
			name, nameOK := item["filename"].(string)
			media, mediaOK := item["media_type"].(string)
			content, contentOK := item["content_base64"].(string)
			sensitivity := "INTERNAL"
			if raw, exists := item["sensitivity"]; exists {
				var ok bool
				sensitivity, ok = raw.(string)
				if !ok {
					unknown = true
				}
			}
			allowed := map[string]bool{"image/jpeg": true, "image/png": true, "application/pdf": true, "text/plain": true, "application/vnd.openxmlformats-officedocument.wordprocessingml.document": true}
			if unknown || !nameOK || len([]rune(name)) < 1 || len([]rune(name)) > 120 || strings.ContainsAny(name, "\r\n") || !mediaOK || !allowed[media] || !contentOK || (sensitivity != "PUBLIC" && sensitivity != "INTERNAL" && sensitivity != "RESTRICTED") {
				add("INVALID_VALUE")
				continue
			}
			bytes, err := base64.StdEncoding.Strict().DecodeString(content)
			if err != nil {
				add("INVALID_FORMAT")
				continue
			}
			if int64(len(bytes)) > s.cmpConfig.attachmentMax {
				add("TOO_LARGE")
				continue
			}
			idBytes := make([]byte, 16)
			if _, err = rand.Read(idBytes); err != nil {
				add("INVALID_VALUE")
				continue
			}
			id := hex.EncodeToString(idBytes)
			metadata = append(metadata, map[string]any{"attachment_id": id, "filename": name, "media_type": media, "size": len(bytes), "uploaded_by": actor, "uploaded_at": time.Now().UTC().Format(time.RFC3339Nano), "sensitivity": sensitivity})
			writes = append(writes, cmpAttachmentWrite{id: id, bytes: bytes})
		}
		next[h] = metadata
	}
	return next, writes, issues
}
func cmpAttachmentCommit(s *state, writes []cmpAttachmentWrite) bool {
	made := []string{}
	for _, write := range writes {
		path := filepath.Join(s.cmpConfig.attachmentPath, write.id)
		if err := os.WriteFile(path, write.bytes, 0600); err != nil {
			for _, old := range made {
				os.Remove(old)
			}
			return false
		}
		made = append(made, path)
	}
	return true
}
func handleCMPAttachment(s *state, w http.ResponseWriter, r *http.Request) {
	if !cmpAuthorize(s, w, r, false) {
		return
	}
	if r.Method != http.MethodGet {
		apiErrorCMP(w, 405, "METHOD_NOT_ALLOWED", "method not allowed", false)
		return
	}
	id := strings.TrimPrefix(r.URL.Path, "/api/compose/attachments/")
	s.mu.Lock()
	defer s.mu.Unlock()
	actor := cmpActorLocked(s, r)
	for mid, records := range s.records {
		m := s.modules[mid]
		for _, record := range records {
			for _, value := range record.Values {
				items, ok := value.([]any)
				if !ok {
					continue
				}
				for _, raw := range items {
					meta, ok := raw.(map[string]any)
					if !ok || meta["attachment_id"] != id {
						continue
					}
					if !cmpPermissionAllowedLocked(s, actor, m, "read", &record) {
						apiErrorCMP(w, 403, "FORBIDDEN", "record permission required", false)
						return
					}
					data, err := os.ReadFile(filepath.Join(s.cmpConfig.attachmentPath, id))
					if err != nil {
						apiErrorCMP(w, 404, "NOT_FOUND", "attachment not found", false)
						return
					}
					filename, _ := meta["filename"].(string)
					jsonResponse(w, 200, map[string]any{"content_type": meta["media_type"], "content_disposition": fmt.Sprintf("attachment; filename=%q", filename), "body": base64.StdEncoding.EncodeToString(data), "body_encoding": "base64"})
					return
				}
			}
		}
	}
	apiErrorCMP(w, 404, "NOT_FOUND", "attachment not found", false)
}
