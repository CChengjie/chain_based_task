package main

import (
	"bytes"
	"context"
	"crypto/hmac"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	_ "embed"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"golang.org/x/crypto/pbkdf2"
	"io"
	"net"
	"net/http"
	"net/http/httptest"
	"net/mail"
	"net/url"
	"os"
	"strings"
	"time"
)

type object = map[string]any

//go:embed city-directory.json
var directoryBytes []byte

type Account struct {
	ID          string    `json:"actor_id"`
	Type        string    `json:"actor_type"`
	Login       string    `json:"login_identifier"`
	Email       string    `json:"email"`
	Name        string    `json:"display_name"`
	Language    string    `json:"preferred_language"`
	Roles       []string  `json:"roles"`
	Departments []string  `json:"department_codes"`
	Districts   []string  `json:"district_codes"`
	Category    string    `json:"contact_category"`
	OptOut      bool      `json:"email_opt_out"`
	Active      bool      `json:"active"`
	Created     time.Time `json:"created_at"`
	Password    string    `json:"password_hash"`
}
type Session struct {
	Account       string
	Created, Used time.Time
}
type Token struct {
	Account, Provider, Subject, Nonce, Verifier, RequestID string
	Expires                                                time.Time
}
type Record struct {
	Kind      string    `json:"kind"`
	Key       any       `json:"key"`
	Draft     object    `json:"draft"`
	Published object    `json:"published"`
	Version   int       `json:"version"`
	Updated   time.Time `json:"updated_at"`
	History   []object  `json:"history"`
}
type Attachment struct {
	ID, Owner, Token, Filename, Media string
	Body                              []byte
	Expires                           time.Time
}
type Data struct {
	IntegrationCredentials map[string]string
	Accounts               map[string]*Account
	Sessions               map[string]*Session
	Tokens                 map[string]Token
	Bindings               map[string]string
	Records                map[string]*Record
	Audit                  []object
	Mail                   map[string]*Delivery
	Attachments            map[string]Attachment
	Identity               object
	Integrations           []object
	Departments, Districts []object
}

func randomID() string {
	b := make([]byte, 32)
	if _, e := rand.Read(b); e != nil {
		panic("entropy unavailable")
	}
	return base64.RawURLEncoding.EncodeToString(b)
}
func digest(s string) string {
	h := sha256.Sum256([]byte(s))
	return base64.RawURLEncoding.EncodeToString(h[:])
}
func passwordHash(p string) string {
	salt := randomID()
	return salt + "." + base64.RawURLEncoding.EncodeToString(pbkdf2.Key([]byte(p), []byte(salt), 120000, 32, sha256.New))
}
func passwordOK(hash, p string) bool {
	a := strings.Split(hash, ".")
	if len(a) != 2 {
		return false
	}
	v := base64.RawURLEncoding.EncodeToString(pbkdf2.Key([]byte(p), []byte(a[0]), 120000, 32, sha256.New))
	return hmac.Equal([]byte(a[1]), []byte(v))
}
func validateSYSConfig(c *config) []string {
	c.Extra = map[string]string{}
	bad := []string{}
	for _, k := range strings.Fields("SESSION_SECRET SEED_STAFF_PASSWORD MAIL_SMTP_ADDR MAIL_SMTP_USERNAME MAIL_SMTP_PASSWORD MAIL_SENDER OIDC_ISSUER_URL OIDC_CLIENT_ID OIDC_CLIENT_SECRET SAML_METADATA_URL SAML_ENTITY_ID") {
		v := os.Getenv(k)
		c.Extra[k] = v
		valid := strings.TrimSpace(v) != ""
		switch k {
		case "SESSION_SECRET":
			valid = len(v) >= 32
		case "MAIL_SMTP_ADDR":
			h, p, e := net.SplitHostPort(v)
			valid = e == nil && h != "" && portNumber(p) > 0 && portNumber(p) <= 65535
		case "MAIL_SENDER":
			a, e := mail.ParseAddress(v)
			valid = e == nil && a.Address == v && strings.HasSuffix(strings.ToLower(v), "@city.example")
		case "OIDC_ISSUER_URL", "SAML_METADATA_URL":
			u, e := url.Parse(v)
			valid = e == nil && u.Host != "" && (u.Scheme == "http" || u.Scheme == "https") && u.User == nil && u.RawQuery == "" && u.Fragment == ""
		}
		if !valid {
			bad = append(bad, k)
		}
	}
	return bad
}
func newData(c config) *Data {
	d := &Data{Accounts: map[string]*Account{}, Sessions: map[string]*Session{}, Tokens: map[string]Token{}, Bindings: map[string]string{}, Records: map[string]*Record{}, Audit: []object{}, Mail: map[string]*Delivery{}, Attachments: map[string]Attachment{}}
	var dir struct {
		Branding               object
		Staff, Constituents    []*Account
		Departments, Districts []object
	}
	_ = json.Unmarshal(directoryBytes, &dir)
	d.Departments = dir.Departments
	d.Districts = dir.Districts
	for _, group := range [][]*Account{dir.Staff, dir.Constituents} {
		for _, a := range group {
			a.ID = randomID()
			a.Active = true
			a.Created = time.Now().UTC()
			a.Password = passwordHash(c.Extra["SEED_STAFF_PASSWORD"])
			a.Type = "staff"
			if len(a.Roles) == 0 {
				a.Type = "constituent"
				a.Roles = []string{"constituent"}
			}
			if a.Departments == nil {
				a.Departments = []string{}
			}
			if a.Districts == nil {
				a.Districts = []string{}
			}
			d.Accounts[a.ID] = a
			d.event(nil, nil, "ACCOUNT", a.ID, "ACCOUNT_CREATED", nil, object{"actor_type": a.Type}, a.Departments, a.Districts)
		}
	}
	add := func(kind, key string, state object, published bool) {
		r := &Record{Kind: kind, Key: key, Draft: state, Version: 1, Updated: time.Now().UTC(), History: []object{}}
		if key == "" {
			r.Key = nil
		}
		if published {
			r.Published = clone(state)
			r.History = append(r.History, object{"version": 1, "published_at": r.Updated, "published_by": nil, "state": clone(state)})
		}
		d.Records[kind+":"+key] = r
	}
	add("BRANDING", "", dir.Branding, false)
	cat := readCatalogue()
	for k, v := range cat.Content {
		o := object{}
		for l, t := range v {
			o[l] = t
		}
		add("CONTENT", k, o, false)
	}
	for k, ctx := range helpContexts {
		o := object{}
		for l, t := range cat.Help[ctx] {
			o[l] = t
		}
		add("HELP", k, o, true)
	}
	d.Identity = object{"version": 1, "oidc": object{"enabled": true, "issuer_url": c.Extra["OIDC_ISSUER_URL"], "client_id": c.Extra["OIDC_CLIENT_ID"], "client_secret_configured": c.Extra["OIDC_CLIENT_SECRET"] != ""}, "saml": object{"enabled": true, "metadata_url": c.Extra["SAML_METADATA_URL"], "entity_id": c.Extra["SAML_ENTITY_ID"]}, "role_mappings": object{}}
	d.Integrations = []object{{"integration_id": "mail", "kind": "MAIL", "configuration": object{"smtp_addr": c.Extra["MAIL_SMTP_ADDR"], "sender": c.Extra["MAIL_SENDER"]}, "credential_configured": true}, {"integration_id": "identity", "kind": "IDENTITY", "configuration": object{"issuer_url": c.Extra["OIDC_ISSUER_URL"], "metadata_url": c.Extra["SAML_METADATA_URL"]}, "credential_configured": true}}
	return d
}
func clone(o object) object {
	if o == nil {
		return nil
	}
	b, _ := json.Marshal(o)
	var n object
	_ = json.Unmarshal(b, &n)
	return n
}
func provisionSYS(ctx context.Context, tx *sql.Tx, c config) error {
	var exists bool
	if e := tx.QueryRowContext(ctx, "SELECT EXISTS(SELECT 1 FROM sys_state WHERE id=1)").Scan(&exists); e != nil {
		return e
	}
	if exists {
		return nil
	}
	d := newData(c)
	// Preserve already accepted help rows when upgrading the foundation.
	rows, e := tx.QueryContext(ctx, "SELECT help_key,content,version,updated_at FROM help_content")
	if e != nil {
		return e
	}
	for rows.Next() {
		var k, content string
		var v int
		var at time.Time
		if e = rows.Scan(&k, &content, &v, &at); e != nil {
			rows.Close()
			return e
		}
		if r := d.Records["HELP:"+k]; r != nil {
			var o object
			if json.Unmarshal([]byte(content), &o) != nil {
				o = clone(r.Draft)
				o["EN"] = content
			}
			r.Draft = o
			r.Published = clone(o)
			r.Version = v
			r.Updated = at
			r.History = []object{{"version": v, "published_at": at, "published_by": nil, "state": clone(o)}}
		}
	}
	rows.Close()
	b, e := json.Marshal(d)
	if e != nil {
		return e
	}
	_, e = tx.ExecContext(ctx, "INSERT INTO sys_state(id,body) VALUES(1,$1) ON CONFLICT DO NOTHING", string(b))
	return e
}
func (s *state) transact(ctx context.Context, fn func(*Data)) error {
	tx, e := s.db.BeginTx(ctx, nil)
	if e != nil {
		return e
	}
	defer tx.Rollback()
	var b []byte
	if e = tx.QueryRowContext(ctx, "SELECT body FROM sys_state WHERE id=1 FOR UPDATE").Scan(&b); e != nil {
		return e
	}
	var d Data
	if e = json.Unmarshal(b, &d); e != nil {
		return e
	}
	before, e := json.Marshal(d)
	if e != nil {
		return e
	}
	fn(&d)
	b, e = json.Marshal(d)
	if e != nil {
		return e
	}
	if bytes.Equal(before, b) {
		return tx.Commit()
	}
	if _, e = tx.ExecContext(ctx, "UPDATE sys_state SET body=$1 WHERE id=1", string(b)); e != nil {
		return e
	}
	return tx.Commit()
}
func (s *state) sysHandler(w http.ResponseWriter, r *http.Request) {
	if s.db == nil || !s.isReady() {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
		return
	}
	out := httptest.NewRecorder()
	out.Header().Set("X-Request-Id", w.Header().Get("X-Request-Id"))
	e := s.transact(r.Context(), func(d *Data) { s.dispatch(d, out, r) })
	if e != nil {
		apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "database dependency is unavailable", true)
		return
	}
	for k, v := range out.Header() {
		w.Header()[k] = v
	}
	w.WriteHeader(out.Code)
	_, _ = w.Write(out.Body.Bytes())
}
func (d *Data) actor(r *http.Request) (*Account, string) {
	c, e := r.Cookie("city311_session")
	if e != nil {
		return nil, ""
	}
	key := digest(c.Value)
	ss := d.Sessions[key]
	if ss == nil {
		return nil, ""
	}
	a := d.Accounts[ss.Account]
	now := time.Now()
	if a == nil || !a.Active || now.Sub(ss.Used) >= 30*time.Minute || now.Sub(ss.Created) >= 8*time.Hour {
		delete(d.Sessions, key)
		return nil, ""
	}
	ss.Used = now
	return a, key
}
func (s *state) session(d *Data, w http.ResponseWriter, a *Account) {
	token := randomID()
	now := time.Now().UTC()
	d.Sessions[digest(token)] = &Session{a.ID, now, now}
	http.SetCookie(w, &http.Cookie{Name: "city311_session", Value: token, Path: "/", HttpOnly: true, Secure: strings.HasPrefix(s.config.BaseURL, "https:"), SameSite: http.SameSiteLaxMode})
	jsonResponse(w, 200, projection(a))
}
func has(a *Account, roles ...string) bool {
	if a == nil {
		return false
	}
	for _, r := range roles {
		for _, v := range a.Roles {
			if r == v {
				return true
			}
		}
	}
	return false
}
func permit(w http.ResponseWriter, a *Account, roles ...string) bool {
	if a == nil {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return false
	}
	if len(roles) > 0 && !has(a, roles...) {
		apiError(w, 403, "FORBIDDEN", "operation is not permitted", false)
		return false
	}
	return true
}
func projection(a *Account) object {
	o := object{"actor_id": nil, "display_name": nil, "application_roles": []string{"public_visitor"}, "department_codes": []string{}, "district_codes": []string{}, "capabilities": []string{"public.read", "account.register", "session.create"}}
	if a != nil {
		o["actor_id"] = a.ID
		o["display_name"] = a.Name
		o["application_roles"] = a.Roles
		o["department_codes"] = a.Departments
		o["district_codes"] = a.Districts
		c := []string{"public.read", "account.profile", "account.credentials", "attachment.stage", "attachment.download", "session.delete"}
		if has(a, "service_agent", "supervisor", "department_manager", "platform_administrator") {
			c = append(c, "audit.read", "mail.preview", "mail.send", "mail.read")
		}
		if has(a, "department_manager", "platform_administrator") {
			c = append(c, "audit.export", "contacts.export")
		}
		if has(a, "platform_administrator") {
			c = append(c, "branding.admin", "content.admin", "help.admin", "identity.admin", "integrations.admin", "accounts.admin")
		}
		o["capabilities"] = c
	}
	return o
}
func profile(a *Account) object {
	o := object{"actor_id": a.ID, "display_name": a.Name, "email": a.Email, "preferred_language": a.Language, "actor_type": a.Type, "login_identifier": a.Login}
	if a.Type == "constituent" {
		o["contact_category"] = a.Category
		o["email_opt_out"] = a.OptOut
	}
	return o
}
func (d *Data) event(r *http.Request, a *Account, entity, id, kind string, before, after object, deps, dists []string) {
	actorType := "system"
	var actorID any
	if a != nil {
		actorType = a.Type
		actorID = a.ID
	}
	corr := "provisioning"
	if r != nil {
		corr = r.Header.Get("X-Request-Id")
		if corr == "" {
			corr = randomID()
		}
	}
	if before == nil {
		before = object{}
	}
	if after == nil {
		after = object{}
	}
	d.Audit = append(d.Audit, object{"event_id": randomID(), "entity_type": entity, "entity_id": id, "event_type": kind, "actor_type": actorType, "actor_id": actorID, "occurred_at": time.Now().UTC().Format(time.RFC3339Nano), "source_channel": "API", "before_values": before, "after_values": after, "correlation_id": corr, "department_codes": deps, "district_codes": dists})
}
func validation(w http.ResponseWriter, field, code string) {
	jsonResponse(w, 422, object{"error": "VALIDATION_ERROR", "message": "invalid field", "retryable": false, "errors": []object{{"field": "/" + field, "code": code}}})
}
func readBody(w http.ResponseWriter, r *http.Request) object {
	var o object
	dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 1<<20))
	if dec.Decode(&o) != nil || o == nil {
		validation(w, "body", "INVALID_VALUE")
		return nil
	}
	var extra any
	if dec.Decode(&extra) != io.EOF {
		validation(w, "body", "INVALID_VALUE")
		return nil
	}
	return o
}
func str(o object, k string) string { v, _ := o[k].(string); return v }
func list(v any) []string {
	b, _ := json.Marshal(v)
	var a []string
	_ = json.Unmarshal(b, &a)
	if a == nil {
		return []string{}
	}
	return a
}
func integer(v any) int {
	switch n := v.(type) {
	case int:
		return n
	case float64:
		return int(n)
	}
	return 0
}
func (d *Data) findLogin(v string) *Account {
	for _, a := range d.Accounts {
		if a.Login == strings.ToLower(v) || strings.EqualFold(a.Email, v) {
			return a
		}
	}
	return nil
}
func (d *Data) revoke(id, keep string) {
	for k, v := range d.Sessions {
		if v.Account == id && k != keep {
			delete(d.Sessions, k)
		}
	}
}
func (d *Data) language(r *http.Request, a *Account) string {
	l := strings.ToUpper(r.URL.Query().Get("language"))
	if supported(l) {
		return l
	}
	if c, e := r.Cookie("city311_language"); e == nil && supported(c.Value) {
		return c.Value
	}
	if a != nil && supported(a.Language) {
		return a.Language
	}
	return "EN"
}
func supported(s string) bool { return s == "EN" || s == "ES" || s == "VI" }
func etag(w http.ResponseWriter, r *http.Request, v int) bool {
	if r.Header.Get("If-Match") == "" {
		apiError(w, 428, "EXPECTED_VERSION_REQUIRED", "expected version required", false)
		return false
	}
	if r.Header.Get("If-Match") != fmt.Sprintf("%q", fmt.Sprint(v)) {
		jsonResponse(w, 409, object{"error": "VERSION_CONFLICT", "message": "version conflict", "retryable": false, "current_version": v})
		return false
	}
	return true
}
