package main

import (
	"net/http"
	"regexp"
	"strconv"
	"strings"
	"time"
)

func recordPath(r *http.Request) (string, string) {
	p := r.URL.Path
	kind := "HELP"
	key := r.PathValue("key")
	if strings.Contains(p, "/branding") {
		kind = "BRANDING"
		key = ""
	} else if strings.Contains(p, "/content") {
		kind = "CONTENT"
	}
	return kind, key
}
func recordView(rec *Record) object {
	return object{"kind": rec.Kind, "key": rec.Key, "draft": rec.Draft, "published": rec.Published, "version": rec.Version, "updated_at": rec.Updated}
}
func (s *state) publicRecord(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	if !requireMethod(w, r, "GET") {
		return
	}
	kind, key := recordPath(r)
	rec := d.Records[kind+":"+key]
	if rec == nil || rec.Published == nil {
		apiError(w, 404, "NOT_FOUND", "published record not found", false)
		return
	}
	if kind == "BRANDING" {
		jsonResponse(w, 200, rec.Published)
		return
	}
	lang := d.language(r, a)
	contentLang := lang
	content := str(rec.Published, lang)
	if content == "" {
		contentLang = "EN"
		content = str(rec.Published, "EN")
	}
	o := object{"language": lang, "content_language": contentLang, "content": content, "version": rec.Version, "updated_at": rec.Updated}
	if kind == "HELP" {
		o["help_key"] = key
		o["context_key"] = helpContexts[key]
	} else {
		o["content_key"] = key
	}
	jsonResponse(w, 200, o)
}
func validDraft(kind string, b object) string {
	if kind != "BRANDING" {
		for k, v := range b {
			if !supported(k) {
				return k
			}
			if _, ok := v.(string); !ok {
				return k
			}
		}
		return ""
	}
	fields := []string{"organisation_name", "logo", "favicon", "public_wallpaper", "login_header", "public_header", "public_footer", "primary_colour", "accent_colour", "font_family"}
	for k := range b {
		if !contains(fields, k) || strings.TrimSpace(str(b, k)) == "" {
			return k
		}
		if k == "font_family" && !contains([]string{"System Sans", "Inter", "Source Sans 3"}, str(b, k)) {
			return k
		}
		if (k == "primary_colour" || k == "accent_colour") && !regexp.MustCompile("^#[0-9a-fA-F]{6}$").MatchString(str(b, k)) {
			return k
		}
	}
	return ""
}
func (s *state) adminRecord(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	kind, key := recordPath(r)
	op := r.PathValue("operation")
	if kind == "CONTENT" && key == "" {
		if !requireMethod(w, r, "GET") {
			return
		}
		items := []object{}
		for _, k := range []string{"HOME", "SERVICE_CATALOGUE", "HELP", "FOOTER", "TERMS"} {
			items = append(items, recordView(d.Records["CONTENT:"+k]))
		}
		jsonResponse(w, 200, object{"items": items})
		return
	}
	rec := d.Records[kind+":"+key]
	if rec == nil {
		apiError(w, 404, "NOT_FOUND", "record not found", false)
		return
	}
	if r.Method == "GET" && op == "" {
		w.Header().Set("ETag", fmtVersion(rec.Version))
		jsonResponse(w, 200, recordView(rec))
		return
	}
	if op == "versions" {
		if !requireMethod(w, r, "GET") {
			return
		}
		items := []object{}
		for i := len(rec.History) - 1; i >= 0; i-- {
			items = append(items, rec.History[i])
		}
		jsonResponse(w, 200, object{"items": items})
		return
	}
	if op == "preview" {
		if !requireMethod(w, r, "POST") {
			return
		}
		jsonResponse(w, 200, object{"kind": kind, "key": rec.Key, "preview_version": rec.Version + 1, "state": rec.Draft, "generated_at": time.Now().UTC()})
		return
	}
	if op == "" {
		if !requireMethod(w, r, "PATCH") {
			return
		}
	} else {
		if !contains([]string{"publish", "rollback"}, op) {
			apiError(w, 404, "NOT_FOUND", "operation not found", false)
			return
		}
		if !requireMethod(w, r, "POST") {
			return
		}
	}
	if !etag(w, r, rec.Version) {
		return
	}
	if op == "" {
		b := readBody(w, r)
		if b == nil {
			return
		}
		if wrapped, ok := b["draft"].(map[string]any); ok {
			b = wrapped
		}
		if f := validDraft(kind, b); f != "" {
			validation(w, f, "INVALID_VALUE")
			return
		}
		for k, v := range b {
			rec.Draft[k] = v
		}
		rec.Version++
		rec.Updated = time.Now().UTC()
		jsonResponse(w, 200, recordView(rec))
		return
	}
	before := clone(rec.Published)
	if op == "rollback" {
		if len(rec.History) < 2 {
			validation(w, "version", "INVALID_VALUE")
			return
		}
		rec.Published = clone(rec.History[len(rec.History)-2]["state"].(map[string]any))
	} else {
		rec.Published = clone(rec.Draft)
	}
	rec.Version++
	rec.Updated = time.Now().UTC()
	rec.History = append(rec.History, object{"version": rec.Version, "published_at": rec.Updated, "published_by": a.ID, "state": clone(rec.Published)})
	d.event(r, a, kind, kind+":"+key, strings.ToUpper(op), before, clone(rec.Published), a.Departments, a.Districts)
	jsonResponse(w, 200, recordView(rec))
}
func fmtVersion(v int) string { return `"` + strconv.Itoa(v) + `"` }
