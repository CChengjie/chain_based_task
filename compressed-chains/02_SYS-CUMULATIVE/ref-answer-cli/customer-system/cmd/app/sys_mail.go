package main

import (
	"bytes"
	"context"
	"crypto/tls"
	"crypto/x509"
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	xhtml "golang.org/x/net/html"
	"html"
	"mime"
	"mime/multipart"
	"net"
	"net/http"
	"net/smtp"
	"net/textproto"
	"net/url"
	"strings"
	"time"
)

//go:embed mail.crt
var mailCertificate []byte

type Delivery struct {
	Issued                          object
	ID                              string `json:"delivery_id"`
	Key                             string `json:"delivery_key"`
	Actor, Idempotency, Fingerprint string
	Message                         object
	State                           string `json:"state"`
	Attempts                        int    `json:"attempts"`
	Outcome                         any    `json:"terminal_outcome"`
	Due                             time.Time
	Departments, Districts          []string
	Correlation                     string
}

func sanitizeHTML(raw string) string {
	z := xhtml.NewTokenizer(strings.NewReader(raw))
	var out strings.Builder
	tags := strings.Fields("p br strong em ul ol li a table thead tbody tr th td")
	attrs := strings.Fields("href title colspan rowspan")
	for {
		tt := z.Next()
		if tt == xhtml.ErrorToken {
			break
		}
		t := z.Token()
		switch tt {
		case xhtml.TextToken:
			out.WriteString(html.EscapeString(t.Data))
		case xhtml.StartTagToken, xhtml.SelfClosingTagToken:
			if !contains(tags, t.Data) {
				continue
			}
			out.WriteString("<" + t.Data)
			for _, a := range t.Attr {
				if !contains(attrs, a.Key) {
					continue
				}
				if a.Key == "href" {
					u, e := url.Parse(strings.TrimSpace(a.Val))
					if e != nil || !(u.Scheme == "" || u.Scheme == "https" || u.Scheme == "http" || u.Scheme == "mailto") {
						continue
					}
				}
				out.WriteString(" " + a.Key + "=\"" + html.EscapeString(a.Val) + "\"")
			}
			out.WriteString(">")
		case xhtml.EndTagToken:
			if contains(tags, t.Data) && t.Data != "br" {
				out.WriteString("</" + t.Data + ">")
			}
		}
	}
	return out.String()
}
func (s *state) message(w http.ResponseWriter, b object) object {
	subject, text := str(b, "subject"), str(b, "text_body")
	recipients := list(b["recipients"])
	var template any
	if k := str(b, "template_key"); k != "" {
		template = k
		l := str(b, "language")
		if !supported(l) {
			l = "EN"
		}
		t := readCatalogue().Mail[k][l]
		if t == nil {
			t = readCatalogue().Mail[k]["EN"]
		}
		if t == nil {
			validation(w, "template_key", "INVALID_VALUE")
			return nil
		}
		if subject == "" {
			subject = t["subject"]
		}
		if text == "" {
			text = t["body"]
		}
	}
	if subject == "" || strings.ContainsAny(subject, "\r\n") {
		validation(w, "subject", "INVALID_VALUE")
		return nil
	}
	if text == "" {
		validation(w, "text_body", "REQUIRED")
		return nil
	}
	if len(recipients) == 0 {
		validation(w, "recipients", "REQUIRED")
		return nil
	}
	for _, v := range recipients {
		if !validEmail(v) {
			validation(w, "recipients", "INVALID_VALUE")
			return nil
		}
	}
	var body any
	if raw, ok := b["html_body"]; ok && raw != nil {
		v, ok := raw.(string)
		if !ok {
			validation(w, "html_body", "INVALID_VALUE")
			return nil
		}
		body = sanitizeHTML(v)
	}
	return object{"subject": subject, "sender": s.config.Extra["MAIL_SENDER"], "recipients": recipients, "text_body": text, "html_body": body, "template_key": template}
}
func deliveryView(m *Delivery) object {
	return object{"delivery_id": m.ID, "delivery_key": m.Key, "recipients": m.Message["recipients"], "state": m.State, "attempts": m.Attempts, "terminal_outcome": m.Outcome}
}
func (s *state) queueMail(d *Data, r *http.Request, a *Account, msg object, key string) *Delivery {
	id := randomID()
	b, _ := json.Marshal(msg)
	m := &Delivery{ID: id, Key: randomID(), Idempotency: key, Fingerprint: digest(string(b)), Message: msg, State: "PENDING", Due: time.Now().UTC()}
	if a != nil {
		m.Actor = a.ID
		m.Departments = a.Departments
		m.Districts = a.Districts
	}
	if r != nil {
		m.Correlation = r.Header.Get("X-Request-Id")
	}
	m.Issued = deliveryView(m)
	d.Mail[id] = m
	d.event(r, a, "MAIL", id, "MAIL_SEND", nil, object{"delivery_key": m.Key, "state": "PENDING"}, m.Departments, m.Districts)
	return m
}
func (s *state) securityMail(d *Data, r *http.Request, a *Account, key, token string) {
	t := readCatalogue().Mail[key][a.Language]
	if t == nil {
		t = readCatalogue().Mail[key]["EN"]
	}
	body := t["body"]
	if token != "" {
		body += "\n" + s.config.BaseURL + "/reset-password?token=" + url.QueryEscape(token)
	}
	s.queueMail(d, r, a, object{"subject": t["subject"], "sender": s.config.Extra["MAIL_SENDER"], "recipients": []string{a.Email}, "text_body": body, "html_body": nil, "template_key": key}, "")
}
func (s *state) mailAPI(d *Data, w http.ResponseWriter, r *http.Request, a *Account) {
	id := r.PathValue("id")
	if id != "" && id != "preview" {
		if !requireMethod(w, r, "GET") {
			return
		}
		m := d.Mail[id]
		if m == nil {
			apiError(w, 404, "NOT_FOUND", "delivery not found", false)
			return
		}
		if !scoped(a, m.Departments, m.Districts) {
			apiError(w, 403, "FORBIDDEN", "delivery outside scope", false)
			return
		}
		jsonResponse(w, 200, deliveryView(m))
		return
	}
	if !requireMethod(w, r, "POST") {
		return
	}
	b := readBody(w, r)
	if b == nil {
		return
	}
	msg := s.message(w, b)
	if msg == nil {
		return
	}
	if id == "preview" {
		jsonResponse(w, 200, msg)
		return
	}
	key := r.Header.Get("Idempotency-Key")
	if strings.TrimSpace(key) == "" {
		validation(w, "Idempotency-Key", "REQUIRED")
		return
	}
	serialized, _ := json.Marshal(msg)
	for _, m := range d.Mail {
		if m.Idempotency == key {
			if m.Actor != a.ID || m.Fingerprint != digest(string(serialized)) {
				apiError(w, 409, "IDEMPOTENCY_CONFLICT", "idempotency key conflicts", false)
				return
			}
			jsonResponse(w, 202, m.Issued)
			return
		}
	}
	m := s.queueMail(d, r, a, msg, key)
	jsonResponse(w, 202, m.Issued)
}
func (s *state) sendSMTP(m *Delivery) error {
	addr := s.config.Extra["MAIL_SMTP_ADDR"]
	host, _, _ := net.SplitHostPort(addr)
	conn, e := net.DialTimeout("tcp", addr, 2*time.Second)
	if e != nil {
		return e
	}
	defer conn.Close()
	_ = conn.SetDeadline(time.Now().Add(2 * time.Second))
	client, e := smtp.NewClient(conn, host)
	if e != nil {
		return e
	}
	defer client.Close()
	roots := x509.NewCertPool()
	roots.AppendCertsFromPEM(mailCertificate)
	if e = client.StartTLS(&tls.Config{ServerName: host, RootCAs: roots, MinVersion: tls.VersionTLS12}); e != nil {
		return e
	}
	if e = client.Auth(smtp.PlainAuth("", s.config.Extra["MAIL_SMTP_USERNAME"], s.config.Extra["MAIL_SMTP_PASSWORD"], host)); e != nil {
		return e
	}
	if e = client.Mail(str(m.Message, "sender")); e != nil {
		return e
	}
	for _, to := range list(m.Message["recipients"]) {
		if e = client.Rcpt(to); e != nil {
			return e
		}
	}
	var buf bytes.Buffer
	fmt.Fprintf(&buf, "From: %s\r\nTo: %s\r\nSubject: %s\r\nMessage-ID: <%s@city.example>\r\nMIME-Version: 1.0\r\n", str(m.Message, "sender"), strings.Join(list(m.Message["recipients"]), ", "), mime.QEncoding.Encode("UTF-8", str(m.Message, "subject")), m.Key)
	if body, ok := m.Message["html_body"].(string); ok {
		var parts bytes.Buffer
		multi := multipart.NewWriter(&parts)
		for _, part := range []struct{ media, body string }{{"text/plain", str(m.Message, "text_body")}, {"text/html", body}} {
			h := textproto.MIMEHeader{}
			h.Set("Content-Type", part.media+"; charset=utf-8")
			p, _ := multi.CreatePart(h)
			_, _ = p.Write([]byte(part.body))
		}
		_ = multi.Close()
		fmt.Fprintf(&buf, "Content-Type: multipart/alternative; boundary=%q\r\n\r\n", multi.Boundary())
		buf.Write(parts.Bytes())
	} else {
		fmt.Fprintf(&buf, "Content-Type: text/plain; charset=utf-8\r\n\r\n%s", str(m.Message, "text_body"))
	}
	writer, e := client.Data()
	if e != nil {
		return e
	}
	if _, e = writer.Write(buf.Bytes()); e != nil {
		return e
	}
	return writer.Close()
}
func retrySMTP(e error) bool {
	var smtpErr *textproto.Error
	if errors.As(e, &smtpErr) {
		return smtpErr.Code == 421 || smtpErr.Code == 451
	}
	return true
}
func (s *state) mailWorker() {
	tick := time.NewTicker(100 * time.Millisecond)
	defer tick.Stop()
	for {
		select {
		case <-s.stop:
			return
		case <-tick.C:
			if !s.isReady() {
				continue
			}
			var selected *Delivery
			ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
			e := s.transact(ctx, func(d *Data) {
				for _, m := range d.Mail {
					if m.State == "PENDING" && !time.Now().Before(m.Due) {
						m.Attempts++
						m.Due = time.Now().Add(10 * time.Second)
						copy := *m
						selected = &copy
						break
					}
				}
			})
			cancel()
			if e != nil || selected == nil {
				continue
			}
			err := s.sendSMTP(selected)
			for {
				ctx, cancel = context.WithTimeout(context.Background(), 3*time.Second)
				persistErr := s.transact(ctx, func(d *Data) {
					m := d.Mail[selected.ID]
					if m == nil || m.State != "PENDING" {
						return
					}
					deliveryResult(m, err, time.Now())
					if m.State != "PENDING" {
						req, _ := http.NewRequest("POST", "/", nil)
						req.Header.Set("X-Request-Id", m.Correlation)
						d.event(req, d.Accounts[m.Actor], "MAIL", m.ID, "MAIL_DELIVERY_OUTCOME", object{"state": "PENDING"}, object{"state": m.State, "attempts": m.Attempts}, m.Departments, m.Districts)
					}
				})
				cancel()
				if persistErr == nil {
					break
				}
				select {
				case <-s.stop:
					return
				case <-time.After(250 * time.Millisecond):
				}
			}
		}
	}
}

func deliveryResult(m *Delivery, err error, now time.Time) {
	if err == nil {
		m.State = "ACCEPTED"
		m.Outcome = "ACCEPTED"
	} else if !retrySMTP(err) || m.Attempts >= 3 {
		m.State = "FAILED"
		m.Outcome = "DELIVERY_FAILED"
	} else {
		delay := time.Second
		if m.Attempts >= 2 {
			delay = 5 * time.Second
		}
		m.Due = now.Add(delay)
	}
}
