package main

import (
	"archive/zip"
	"bytes"
	"encoding/base64"
	"io"
	"mime"
	"net/http"
	"path/filepath"
	"strings"
	"time"
	"unicode/utf8"
)

func (s *state) attachments(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	if r.URL.Path == "/api/v1/portal/attachments" {
		if !requireMethod(w, r, "POST") {
			return
		}
		r.Body = http.MaxBytesReader(w, r.Body, (10<<20)+(1<<20))
		if e := r.ParseMultipartForm(1 << 20); e != nil {
			validation(w, "file", "INVALID_VALUE")
			return
		}
		if r.MultipartForm == nil {
			validation(w, "file", "REQUIRED")
			return
		}
		if r.MultipartForm != nil {
			defer r.MultipartForm.RemoveAll()
		}
		count := 0
		for _, files := range r.MultipartForm.File {
			count += len(files)
		}
		if count != 1 {
			validation(w, "file", "INVALID_VALUE")
			return
		}
		var filename, media string
		var body []byte
		for _, files := range r.MultipartForm.File {
			for _, f := range files {
				filename = filepath.Base(strings.ReplaceAll(f.Filename, "\\", "/"))
				if n := utf8.RuneCountInString(filename); n < 1 || n > 120 || strings.ContainsAny(filename, "\r\n\x00") {
					validation(w, "filename", "INVALID_VALUE")
					return
				}
				src, e := f.Open()
				if e != nil {
					validation(w, "file", "INVALID_VALUE")
					return
				}
				body, e = io.ReadAll(io.LimitReader(src, (10<<20)+1))
				src.Close()
				if e != nil || len(body) > 10<<20 {
					validation(w, "size", "TOO_LARGE")
					return
				}
				media, _, _ = mime.ParseMediaType(f.Header.Get("Content-Type"))
				detected := http.DetectContentType(body)
				switch media {
				case "image/jpeg", "image/png", "application/pdf":
					if detected != media {
						validation(w, "media_type", "INVALID_VALUE")
						return
					}
				case "text/plain":
					if !utf8.Valid(body) || bytes.ContainsRune(body, 0) {
						validation(w, "media_type", "INVALID_VALUE")
						return
					}
				case "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
					z, e := zip.NewReader(bytes.NewReader(body), int64(len(body)))
					if e != nil {
						validation(w, "media_type", "INVALID_VALUE")
						return
					}
					hasDoc, hasTypes := false, false
					for _, f := range z.File {
						if f.Name == "word/document.xml" {
							hasDoc = true
						}
						if f.Name == "[Content_Types].xml" {
							hasTypes = true
						}
					}
					if !hasDoc || !hasTypes {
						validation(w, "media_type", "INVALID_VALUE")
						return
					}
				default:
					validation(w, "media_type", "INVALID_VALUE")
					return
				}
			}
		}
		id, token := randomID(), randomID()
		owner := ""
		if a != nil {
			owner = a.ID
		}
		expires := time.Now().UTC().Add(time.Hour)
		d.Attachments[id] = Attachment{id, owner, digest(token), filename, media, body, expires}
		jsonResponse(w, 201, object{"attachment_id": id, "attachment_token": token, "filename": filename, "media_type": media, "size": len(body), "expires_at": expires})
		return
	}
	if !requireMethod(w, r, "GET") {
		return
	}
	id := r.PathValue("id")
	f, ok := d.Attachments[id]
	if ok && f.Owner == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return
	}
	if !permit(w, a) {
		return
	}
	if !ok {
		apiError(w, 404, "NOT_FOUND", "attachment not found", false)
		return
	}
	if f.Owner != a.ID {
		apiError(w, 403, "FORBIDDEN", "attachment outside scope", false)
		return
	}
	jsonResponse(w, 200, object{"content_type": f.Media, "content_disposition": mime.FormatMediaType("attachment", map[string]string{"filename": f.Filename}), "body": base64.StdEncoding.EncodeToString(f.Body), "body_encoding": "base64"})
}
