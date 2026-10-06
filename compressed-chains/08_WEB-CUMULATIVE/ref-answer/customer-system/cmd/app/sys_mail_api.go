package main

import (
	"crypto/tls"
	"crypto/x509"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	xhtml "golang.org/x/net/html"
	"html"
	"io"
	"net"
	"net/http"
	"net/mail"
	"net/smtp"
	"net/textproto"
	"net/url"
	"os"
	"sort"
	"strings"
	"time"
	"unicode"
)

type sysMailMessage struct {
	Subject    string   `json:"subject"`
	Sender     string   `json:"sender"`
	Recipients []string `json:"recipients"`
	Text       string   `json:"text_body"`
	HTML       *string  `json:"html_body"`
	Template   *string  `json:"template_key"`
}
type sysMailDelivery struct {
	ID          string         `json:"delivery_id"`
	Key         string         `json:"delivery_key"`
	Actor       string         `json:"actor_id"`
	Fingerprint string         `json:"-"`
	Message     sysMailMessage `json:"message"`
	Recipients  []string       `json:"recipients"`
	State       string         `json:"delivery_state"`
	Attempts    int            `json:"attempts"`
	Outcome     any            `json:"terminal_outcome"`
}
type sysMailStore struct {
	Deliveries   map[string]sysMailDelivery `json:"deliveries"`
	Keys         map[string]string          `json:"keys"`
	Fingerprints map[string]string          `json:"fingerprints"`
}

func (s *state) sysMailStoreLocked() sysMailStore {
	v := sysMailStore{}
	_ = json.Unmarshal([]byte(s.values["sys.mail.deliveries"]), &v)
	if v.Deliveries == nil {
		v.Deliveries = map[string]sysMailDelivery{}
	}
	if v.Keys == nil {
		v.Keys = map[string]string{}
	}
	if v.Fingerprints == nil {
		v.Fingerprints = map[string]string{}
	}
	return v
}
func (s *state) saveSysMailLocked(v sysMailStore) {
	b, _ := json.Marshal(v)
	s.values["sys.mail.deliveries"] = string(b)
	s.saveLocked()
}
func sysMailAuthorize(s *state, w http.ResponseWriter, r *http.Request) (string, bool) {
	s.mu.Lock()
	defer s.mu.Unlock()
	a := actorFrom(r, s)
	if a == "" {
		apiError(w, 401, "UNAUTHENTICATED", "authentication required", false)
		return "", false
	}
	for _, role := range []string{"service_agent", "supervisor", "department_manager", "platform_administrator"} {
		if s.permitted(a, role) || s.users[a].ActorType == role {
			return a, true
		}
	}
	apiError(w, 403, "FORBIDDEN", "role required", false)
	return "", false
}
func sanitizeSysMailHTML(value string) string {
	z := xhtml.NewTokenizer(strings.NewReader(value))
	allowed := map[string]bool{}
	for _, v := range strings.Fields("p br strong em ul ol li a table thead tbody tr th td") {
		allowed[v] = true
	}
	attrs := map[string]bool{"href": true, "title": true, "colspan": true, "rowspan": true}
	var out strings.Builder
	for {
		tt := z.Next()
		switch tt {
		case xhtml.ErrorToken:
			return out.String()
		case xhtml.TextToken:
			out.WriteString(html.EscapeString(string(z.Text())))
		case xhtml.StartTagToken, xhtml.SelfClosingTagToken:
			token := z.Token()
			if !allowed[token.Data] {
				continue
			}
			out.WriteString("<" + token.Data)
			for _, a := range token.Attr {
				if !attrs[a.Key] {
					continue
				}
				if a.Key == "href" {
					v := strings.ToLower(strings.TrimSpace(a.Val))
					u, err := url.Parse(v)
					if err != nil || strings.IndexFunc(v, unicode.IsControl) >= 0 || (u.Scheme != "" && u.Scheme != "https" && u.Scheme != "http" && u.Scheme != "mailto") {
						continue
					}
				}
				out.WriteString(" " + a.Key + "=\"" + html.EscapeString(a.Val) + "\"")
			}
			out.WriteString(">")
		case xhtml.EndTagToken:
			t := z.Token()
			if allowed[t.Data] && t.Data != "br" {
				out.WriteString("</" + t.Data + ">")
			}
		}
	}
}
func decodeSysMail(w http.ResponseWriter, r *http.Request) (sysMailMessage, bool) {
	var m sysMailMessage
	if json.NewDecoder(io.LimitReader(r.Body, 2<<20)).Decode(&m) != nil {
		attachmentValidation(w, "body")
		return m, false
	}
	m.Sender = os.Getenv("MAIL_SENDER")
	field := ""
	if strings.TrimSpace(m.Subject) == "" || strings.ContainsAny(m.Subject, "\r\n") {
		field = "subject"
	} else if len(m.Recipients) == 0 {
		field = "recipients"
	} else if strings.TrimSpace(m.Text) == "" {
		field = "text_body"
	}
	for _, to := range m.Recipients {
		a, e := mail.ParseAddress(to)
		if e != nil || a.Address != to || strings.ContainsAny(to, "\r\n") {
			field = "recipients"
		}
	}
	if field != "" {
		attachmentValidation(w, field)
		return m, false
	}
	if m.HTML != nil {
		v := sanitizeSysMailHTML(*m.HTML)
		m.HTML = &v
	}
	return m, true
}
func init() { registrations = append(registrations, registerSYSMailAPI) }
func registerSYSMailAPI(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/mail/preview", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		if _, ok := sysMailAuthorize(s, w, r); !ok {
			return
		}
		m, ok := decodeSysMail(w, r)
		if ok {
			jsonResponse(w, 200, m)
		}
	})
	mux.HandleFunc("/api/v1/staff/mail", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "POST") {
			return
		}
		actor, ok := sysMailAuthorize(s, w, r)
		if !ok {
			return
		}
		key := r.Header.Get("Idempotency-Key")
		if strings.TrimSpace(key) == "" {
			attachmentValidation(w, "Idempotency-Key")
			return
		}
		m, ok := decodeSysMail(w, r)
		if !ok {
			return
		}
		normalized := m
		normalized.Recipients = append([]string(nil), m.Recipients...)
		sort.Strings(normalized.Recipients)
		b, _ := json.Marshal(normalized)
		fingerprint := requestFingerprint(b)
		s.mu.Lock()
		store := s.sysMailStoreLocked()
		if id, exists := store.Keys[key]; exists {
			d := store.Deliveries[id]
			if d.Actor != actor || store.Fingerprints[id] != fingerprint {
				s.mu.Unlock()
				apiError(w, 409, "IDEMPOTENCY_CONFLICT", "key already used", false)
				return
			}
			s.mu.Unlock()
			jsonResponse(w, 202, d)
			return
		}
		id := fmt.Sprintf("mail_%d_%d", time.Now().UnixNano(), len(store.Deliveries))
		d := sysMailDelivery{ID: id, Key: id, Actor: actor, Message: m, Recipients: m.Recipients, State: "PENDING"}
		store.Deliveries[id] = d
		store.Keys[key] = id
		store.Fingerprints[id] = fingerprint
		s.saveSysMailLocked(store)
		s.recordLocked(actor, id, "mail.created", sysRequestAuditMetadata(w, r, nil))
		s.mu.Unlock()
		go s.attemptSysMail(id)
		jsonResponse(w, 202, d)
	})
	mux.HandleFunc("/api/v1/staff/mail/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, "GET") {
			return
		}
		if _, ok := sysMailAuthorize(s, w, r); !ok {
			return
		}
		id := strings.TrimPrefix(r.URL.Path, "/api/v1/staff/mail/")
		s.mu.Lock()
		d, ok := s.sysMailStoreLocked().Deliveries[id]
		s.mu.Unlock()
		if !ok {
			apiError(w, 404, "NOT_FOUND", "delivery not found", false)
			return
		}
		jsonResponse(w, 200, d)
	})
}
func (s *state) attemptSysMail(id string) {
	for i, delay := range []time.Duration{0, time.Second, 5 * time.Second} {
		if delay > 0 {
			time.Sleep(delay)
		}
		s.mu.Lock()
		store := s.sysMailStoreLocked()
		d, ok := store.Deliveries[id]
		if !ok || d.State != "PENDING" {
			s.mu.Unlock()
			return
		}
		d.Attempts = i + 1
		store.Deliveries[id] = d
		s.saveSysMailLocked(store)
		s.mu.Unlock()
		err := sendSysMessage(d.Message, d.Key)
		retry := err != nil
		if e, ok := err.(*textproto.Error); ok {
			retry = e.Code == 421 || e.Code == 451
		}
		s.mu.Lock()
		store = s.sysMailStoreLocked()
		d = store.Deliveries[id]
		if err == nil {
			d.State = "ACCEPTED"
			d.Outcome = map[string]any{"status": "ACCEPTED"}
		} else if !retry || i == 2 {
			d.State = "FAILED"
			d.Outcome = map[string]any{"status": "FAILED", "retryable": retry}
		}
		store.Deliveries[id] = d
		s.saveSysMailLocked(store)
		s.mu.Unlock()
		if err == nil || !retry {
			return
		}
	}
}
func sendSysMessage(m sysMailMessage, key string) error {
	addr := os.Getenv("MAIL_SMTP_ADDR")
	host, _, err := net.SplitHostPort(addr)
	if err != nil {
		return err
	}
	conn, err := net.DialTimeout("tcp", addr, 5*time.Second)
	if err != nil {
		return err
	}
	_ = conn.SetDeadline(time.Now().Add(5 * time.Second))
	c, err := smtp.NewClient(conn, host)
	if err != nil {
		conn.Close()
		return err
	}
	defer c.Close()
	tlsConfig := &tls.Config{ServerName: host, MinVersion: tls.VersionTLS12}
	if caPath := os.Getenv("SSL_CERT_FILE"); caPath != "" {
		roots, err := x509.SystemCertPool()
		if err != nil {
			return err
		}
		ca, err := os.ReadFile(caPath)
		if err != nil {
			return err
		}
		if !roots.AppendCertsFromPEM(ca) {
			return errors.New("configured SMTP CA file contains no certificates")
		}
		tlsConfig.RootCAs = roots
	}
	if err = c.StartTLS(tlsConfig); err != nil {
		return err
	}
	if err = c.Auth(smtp.PlainAuth("", os.Getenv("MAIL_SMTP_USERNAME"), os.Getenv("MAIL_SMTP_PASSWORD"), host)); err != nil {
		return err
	}
	if err = c.Mail(m.Sender); err != nil {
		return err
	}
	for _, to := range m.Recipients {
		if err = c.Rcpt(to); err != nil {
			return err
		}
	}
	w, err := c.Data()
	if err != nil {
		return err
	}
	headers := "From: " + m.Sender + "\r\nTo: " + strings.Join(m.Recipients, ", ") + "\r\nSubject: =?UTF-8?B?" + base64.StdEncoding.EncodeToString([]byte(m.Subject)) + "?=\r\nX-City311-Delivery-Key: " + key + "\r\nMIME-Version: 1.0\r\n"
	body := "Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" + base64.StdEncoding.EncodeToString([]byte(m.Text)) + "\r\n"
	if m.HTML != nil {
		boundary := "city311_" + key
		body = "Content-Type: multipart/alternative; boundary=\"" + boundary + "\"\r\n\r\n--" + boundary + "\r\n" + body + "--" + boundary + "\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" + base64.StdEncoding.EncodeToString([]byte(*m.HTML)) + "\r\n--" + boundary + "--\r\n"
	}
	_, err = io.WriteString(w, headers+body)
	if closeErr := w.Close(); err == nil {
		err = closeErr
	}
	return err
}
