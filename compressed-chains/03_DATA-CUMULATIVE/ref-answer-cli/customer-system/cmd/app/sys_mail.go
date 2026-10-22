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
	stdhtml "html"
	"io"
	"mime"
	"mime/multipart"
	"mime/quotedprintable"
	"net"
	"net/http"
	"net/mail"
	"net/smtp"
	"net/textproto"
	"os"
	"sort"
	"strings"
	"time"

	"golang.org/x/net/html"
	"golang.org/x/net/html/atom"
)

//go:embed city-mail.crt
var cityMailCertificate []byte

type mailMessage struct {
	Subject    string   `json:"subject"`
	Sender     string   `json:"sender"`
	Recipients []string `json:"recipients"`
	Text       string   `json:"text_body"`
	HTML       *string  `json:"html_body"`
	Template   *string  `json:"template_key"`
}

type mailDelivery struct {
	ID          string      `json:"delivery_id"`
	Key         string      `json:"delivery_key"`
	Actor       string      `json:"actor"`
	Message     mailMessage `json:"message"`
	State       string      `json:"delivery_state"`
	Attempts    int         `json:"attempts"`
	Outcome     string      `json:"terminal_outcome,omitempty"`
	NextAttempt time.Time   `json:"next_attempt"`
	CreatedAt   time.Time   `json:"created_at"`
	Correlation string      `json:"request_id"`
}

func init() { registrations = append(registrations, registerSYSMail) }

func sanitizeMailHTML(source string) string {
	nodes, err := html.ParseFragment(strings.NewReader(source), &html.Node{Type: html.ElementNode, Data: "div", DataAtom: atom.Div})
	if err != nil {
		return stdhtml.EscapeString(source)
	}
	allowed := map[string]bool{"p": true, "br": true, "strong": true, "em": true, "ul": true, "ol": true, "li": true, "a": true, "table": true, "thead": true, "tbody": true, "tr": true, "th": true, "td": true}
	var out strings.Builder
	var visit func(*html.Node)
	visit = func(n *html.Node) {
		if n.Type == html.TextNode {
			out.WriteString(stdhtml.EscapeString(n.Data))
			return
		}
		tag := n.Type == html.ElementNode && allowed[n.Data]
		if tag {
			out.WriteString("<" + n.Data)
			for _, attribute := range n.Attr {
				if attribute.Namespace != "" {
					continue
				}
				switch attribute.Key {
				case "href", "title", "colspan", "rowspan":
				default:
					continue
				}
				if attribute.Key == "href" {
					value := strings.ToLower(strings.TrimSpace(attribute.Val))
					if strings.ContainsAny(value, "\r\n\t") || (strings.Contains(value, ":") && !strings.HasPrefix(value, "https:") && !strings.HasPrefix(value, "http:") && !strings.HasPrefix(value, "mailto:")) {
						continue
					}
				}
				out.WriteString(" " + attribute.Key + `="` + stdhtml.EscapeString(attribute.Val) + `"`)
			}
			out.WriteByte('>')
		}
		for child := n.FirstChild; child != nil; child = child.NextSibling {
			visit(child)
		}
		if tag && n.Data != "br" {
			out.WriteString("</" + n.Data + ">")
		}
	}
	for _, node := range nodes {
		visit(node)
	}
	return out.String()
}

func mailEnvelopeAddress(value string) (string, error) {
	if strings.ContainsAny(value, "\r\n") {
		return "", errors.New("invalid mail address")
	}
	address, err := mail.ParseAddress(value)
	if err != nil {
		return "", err
	}
	// ParseAddress unquotes the local part; String restores required quoting.
	return strings.Trim((&mail.Address{Address: address.Address}).String(), "<>"), nil
}

func validMailAddress(value string) bool {
	_, err := mailEnvelopeAddress(value)
	return err == nil
}

func parseMailMessage(r *http.Request) (mailMessage, bool) {
	var message mailMessage
	if !decodeCredentialBody(r, &message) {
		return message, false
	}
	message.Sender = os.Getenv("MAIL_SENDER")
	if message.Template != nil {
		if templates, ok := securityTemplates[*message.Template]; ok {
			if message.Subject == "" {
				message.Subject = templates["EN"].subject
			}
			if message.Text == "" {
				message.Text = templates["EN"].body
			}
		} else {
			return message, false
		}
	}
	if strings.TrimSpace(message.Subject) == "" || strings.ContainsAny(message.Subject, "\r\n") || strings.TrimSpace(message.Text) == "" || !validMailAddress(message.Sender) || len(message.Recipients) == 0 {
		return message, false
	}
	for _, recipient := range message.Recipients {
		if !validMailAddress(recipient) {
			return message, false
		}
	}
	sort.Strings(message.Recipients)
	recipients := message.Recipients[:0]
	for _, recipient := range message.Recipients {
		if len(recipients) == 0 || recipients[len(recipients)-1] != recipient {
			recipients = append(recipients, recipient)
		}
	}
	message.Recipients = recipients
	if message.HTML != nil {
		value := sanitizeMailHTML(*message.HTML)
		message.HTML = &value
	}
	return message, true
}

func mailContentEqual(a, b mailMessage) bool {
	x, _ := json.Marshal(a)
	y, _ := json.Marshal(b)
	return bytes.Equal(x, y)
}
func saveMailLocked(s *state, delivery mailDelivery) {
	s.initData()
	status := "PENDING"
	progress := 0
	var result, errorValue any
	if delivery.State == "ACCEPTED" {
		status = "SUCCEEDED"
		progress = 100
		result = map[string]any{"delivery_id": delivery.ID, "delivery_state": delivery.State}
	} else if delivery.State == "FAILED" {
		status = "FAILED"
		progress = 100
		errorValue = map[string]any{"error": "OPERATION_FAILED", "message": "mail delivery failed", "retryable": false}
	}
	s.data.Operations[delivery.ID] = object{"operation_id": delivery.ID, "kind": "MAIL_DELIVERY", "status": status, "progress": progress, "result": result, "error": errorValue, "created_at": delivery.CreatedAt.UTC().Format(time.RFC3339Nano), "updated_at": nowUTC(), "actor": delivery.Actor}

	b, _ := json.Marshal(delivery)
	s.values["mail/"+delivery.ID] = string(b)
	s.saveLocked()
}
func readMailLocked(s *state, id string) (mailDelivery, bool) {
	var delivery mailDelivery
	err := json.Unmarshal([]byte(s.values["mail/"+id]), &delivery)
	return delivery, err == nil && delivery.ID != ""
}
func mailInScopeLocked(s *state, actor, id string) bool {
	if s.hasRole(actor, "platform_administrator") {
		return true
	}
	// The creation event and delivery commit together; later sender membership
	// changes must not move the historical record to another department.
	for _, event := range s.audit {
		if event.Object == id && event.Action == "mail.created" {
			return s.inScope(actor, event.Departments, event.Districts)
		}
	}
	return false
}
func queueMailLocked(s *state, actor string, message mailMessage) (mailDelivery, error) {
	id, err := newSessionToken()
	if err != nil {
		return mailDelivery{}, err
	}
	now := time.Now().UTC()
	delivery := mailDelivery{ID: id, Key: id, Actor: actor, Message: message, State: "PENDING", NextAttempt: now, CreatedAt: now, Correlation: s.requestID}
	saveMailLocked(s, delivery)
	return delivery, s.transactionError
}
func mailAccepted(delivery mailDelivery) map[string]string {
	return map[string]string{"operation_id": delivery.ID, "delivery_id": delivery.ID, "delivery_key": delivery.Key}
}

func registerSYSMail(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/staff/mail/preview", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		_, ok := requireRoleLocked(w, r, s, "service_agent", "supervisor", "department_manager", "platform_administrator")
		s.mu.Unlock()
		if !ok {
			return
		}
		message, ok := parseMailMessage(r)
		if !ok {
			sysValidationError(w, "message", "INVALID_VALUE")
			return
		}
		jsonResponse(w, 200, message)
	})
	mux.HandleFunc("/api/v1/staff/mail", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodPost) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "service_agent", "supervisor", "department_manager", "platform_administrator")
		if !ok {
			return
		}
		message, ok := parseMailMessage(r)
		key := strings.TrimSpace(r.Header.Get("Idempotency-Key"))
		if !ok || key == "" {
			sysValidationError(w, "message", "INVALID_VALUE")
			return
		}
		index := "mail-key/" + resetTokenDigest(key)
		if previous := s.values[index]; previous != "" {
			delivery, exists := readMailLocked(s, previous)
			if !exists {
				apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "delivery unavailable", true)
				return
			}
			if delivery.Actor != actor || !mailContentEqual(delivery.Message, message) {
				apiError(w, 409, "IDEMPOTENCY_CONFLICT", "idempotency key already used", false)
				return
			}
			jsonResponse(w, 202, mailAccepted(delivery))
			return
		}
		delivery, err := queueMailLocked(s, actor, message)
		if err != nil {
			apiError(w, 503, "TEMPORARILY_UNAVAILABLE", "delivery unavailable", true)
			return
		}
		s.values[index] = delivery.ID
		s.recordLocked(actor, delivery.ID, "mail.created", nil)
		jsonResponse(w, 202, mailAccepted(delivery))
	})
	mux.HandleFunc("/api/v1/staff/mail/", func(w http.ResponseWriter, r *http.Request) {
		if !requireMethod(w, r, http.MethodGet) {
			return
		}
		s.mu.Lock()
		defer s.mu.Unlock()
		actor, ok := requireRoleLocked(w, r, s, "service_agent", "supervisor", "department_manager", "platform_administrator")
		if !ok {
			return
		}
		delivery, exists := readMailLocked(s, strings.TrimPrefix(r.URL.Path, "/api/v1/staff/mail/"))
		if !exists {
			apiError(w, 404, "NOT_FOUND", "delivery not found", false)
			return
		}
		if !mailInScopeLocked(s, actor, delivery.ID) {
			forbidden(w)
			return
		}
		result := map[string]any{"delivery_id": delivery.ID, "delivery_key": delivery.Key, "recipients": delivery.Message.Recipients, "delivery_state": delivery.State, "attempts": delivery.Attempts}
		if delivery.Outcome != "" {
			result["terminal_outcome"] = delivery.Outcome
		}
		jsonResponse(w, 200, result)
	})
}

func mailRetryDelay(attempt int) time.Duration {
	if attempt == 1 {
		return time.Second
	}
	return 5 * time.Second
}
func retryableMailError(err error) bool {
	var response *textproto.Error
	if errors.As(err, &response) {
		return response.Code >= 400 && response.Code < 500
	}
	return err != nil
}
func mailFailureCode(err error) string {
	var response *textproto.Error
	if errors.As(err, &response) {
		return fmt.Sprintf("SMTP_%d", response.Code)
	}
	return "UNREACHABLE"
}

// Only committed outbox records are sent. The request transaction lock prevents
// a worker from observing or persisting a request that has not committed yet.
func startMailWorker(s *state) {
	go func() {
		ticker := time.NewTicker(100 * time.Millisecond)
		defer ticker.Stop()
		for {
			select {
			case <-s.stop:
				return
			case <-ticker.C:
				processMailDue(s)
			}
		}
	}()
}

// The worker commits a delivery update and its terminal audit together. Failed
// persistence restores the complete committed snapshot, including audit state.
func commitMailDeliveryLocked(s *state, delivery mailDelivery) bool {
	priorActor := s.currentActor
	defer func() { s.currentActor = priorActor }()
	s.currentActor = s.users[delivery.Actor].ID
	previous, err := json.Marshal(s.snapshot())
	s.transactionError = err
	if err != nil {
		return false
	}
	old, _ := readMailLocked(s, delivery.ID)
	active, correlation := s.requestActive, s.requestID
	s.requestActive = true
	saveMailLocked(s, delivery)
	if delivery.State != "PENDING" && old.State == "PENDING" {
		s.requestID = delivery.Correlation
		s.recordLocked(delivery.Actor, delivery.ID, "mail.delivery_outcome", map[string]string{"delivery_state": delivery.State, "terminal_outcome": delivery.Outcome})
		event := &s.audit[len(s.audit)-1]
		event.Before = map[string]any{"delivery_state": old.State, "attempts": old.Attempts}
		event.After["attempts"] = delivery.Attempts
	}
	s.requestActive, s.requestID = active, correlation
	s.saveLocked()
	if s.transactionError != nil {
		var restored persistedState
		_ = json.Unmarshal(previous, &restored)
		s.restore(restored)
		return false
	}
	return true
}

func processMailDue(s *state) {
	s.txMu.Lock()
	defer s.txMu.Unlock()
	release, leaseErr := s.databaseLease(true)
	if leaseErr != nil {
		return
	}
	defer release()
	s.mu.Lock()
	// Preserve the completed SMTP attempt until its result and audit commit.
	// Retrying persistence must not repeat an accepted external side effect.
	if s.mailResult != nil {
		if commitMailDeliveryLocked(s, *s.mailResult) {
			s.mailResult = nil
		}
		s.mu.Unlock()
		return
	}
	var delivery mailDelivery
	for key := range s.values {
		if strings.HasPrefix(key, "mail/") {
			item, ok := readMailLocked(s, strings.TrimPrefix(key, "mail/"))
			if ok && item.State == "PENDING" && !time.Now().Before(item.NextAttempt) {
				delivery = item
				break
			}
		}
	}
	if delivery.ID == "" {
		s.mu.Unlock()
		return
	}
	if delivery.Attempts >= 3 {
		delivery.State = "FAILED"
		delivery.Outcome = "ATTEMPTS_EXHAUSTED"
		commitMailDeliveryLocked(s, delivery)
		s.mu.Unlock()
		return
	}
	delivery.Attempts++
	if !commitMailDeliveryLocked(s, delivery) {
		s.mu.Unlock()
		return
	}
	ctx := s.ctx
	if ctx == nil {
		ctx = context.Background()
	}
	password := s.values["mail/credential"]
	if password == "" {
		password = os.Getenv("MAIL_SMTP_PASSWORD")
	}
	s.mu.Unlock()
	err := sendMailMessageWithPassword(ctx, delivery.Message, delivery.Key, password)
	s.mu.Lock()
	defer s.mu.Unlock()
	if err == nil {
		delivery.State = "ACCEPTED"
		delivery.Outcome = "ACCEPTED"
	} else if delivery.Attempts >= 3 || !retryableMailError(err) {
		delivery.State = "FAILED"
		delivery.Outcome = mailFailureCode(err)
	} else {
		delivery.NextAttempt = time.Now().Add(mailRetryDelay(delivery.Attempts))
	}
	if !commitMailDeliveryLocked(s, delivery) {
		s.mailResult = &delivery
	}
}

func mailWire(message mailMessage, key string) ([]byte, error) {
	var result bytes.Buffer
	fmt.Fprintf(&result, "From: %s\r\nTo: %s\r\nSubject: %s\r\nMessage-ID: <%s@city311>\r\nMIME-Version: 1.0\r\n", message.Sender, strings.Join(message.Recipients, ", "), mime.QEncoding.Encode("utf-8", message.Subject), key)
	if message.HTML == nil {
		result.WriteString("Content-Type: text/plain; charset=utf-8\r\nContent-Transfer-Encoding: quoted-printable\r\n\r\n")
		writer := quotedprintable.NewWriter(&result)
		_, err := io.WriteString(writer, message.Text)
		if err != nil {
			return nil, err
		}
		if err = writer.Close(); err != nil {
			return nil, err
		}
	} else {
		writer := multipart.NewWriter(&result)
		fmt.Fprintf(&result, "Content-Type: multipart/alternative; boundary=%q\r\n\r\n", writer.Boundary())
		for _, part := range []struct{ kind, text string }{{"text/plain", message.Text}, {"text/html", *message.HTML}} {
			header := textproto.MIMEHeader{"Content-Type": {part.kind + "; charset=utf-8"}, "Content-Transfer-Encoding": {"quoted-printable"}}
			output, err := writer.CreatePart(header)
			if err != nil {
				return nil, err
			}
			encoded := quotedprintable.NewWriter(output)
			_, err = io.WriteString(encoded, part.text)
			if err != nil {
				return nil, err
			}
			if err = encoded.Close(); err != nil {
				return nil, err
			}
		}
		if err := writer.Close(); err != nil {
			return nil, err
		}
	}
	return result.Bytes(), nil
}

func sendMailMessage(ctx context.Context, message mailMessage, key string) error {
	return sendMailMessageWithPassword(ctx, message, key, os.Getenv("MAIL_SMTP_PASSWORD"))
}

func sendMailMessageWithPassword(ctx context.Context, message mailMessage, key, password string) error {
	addr := os.Getenv("MAIL_SMTP_ADDR")
	host, _, err := net.SplitHostPort(addr)
	if err != nil {
		return err
	}
	ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()
	connection, err := (&net.Dialer{}).DialContext(ctx, "tcp", addr)
	if err != nil {
		return err
	}
	defer connection.Close()
	stop := context.AfterFunc(ctx, func() { _ = connection.Close() })
	defer stop()
	_ = connection.SetDeadline(time.Now().Add(2 * time.Second))
	client, err := smtp.NewClient(connection, host)
	if err != nil {
		return err
	}
	defer client.Close()
	roots, err := x509.SystemCertPool()
	if err != nil || roots == nil {
		roots = x509.NewCertPool()
	}
	if !roots.AppendCertsFromPEM(cityMailCertificate) {
		return errors.New("invalid City mail trust certificate")
	}
	if err = client.StartTLS(&tls.Config{ServerName: host, MinVersion: tls.VersionTLS12, RootCAs: roots}); err != nil {
		return err
	}
	if err = client.Auth(smtp.PlainAuth("", os.Getenv("MAIL_SMTP_USERNAME"), password, host)); err != nil {
		return err
	}
	sender, err := mailEnvelopeAddress(message.Sender)
	if err != nil {
		return err
	}
	if err = client.Mail(sender); err != nil {
		return err
	}
	for _, recipient := range message.Recipients {
		address, err := mailEnvelopeAddress(recipient)
		if err != nil {
			return err
		}
		if err = client.Rcpt(address); err != nil {
			return err
		}
	}
	wire, err := mailWire(message, key)
	if err != nil {
		return err
	}
	writer, err := client.Data()
	if err != nil {
		return err
	}
	if _, err = writer.Write(wire); err != nil {
		_ = writer.Close()
		return err
	}
	return writer.Close()
}

type securityTemplate struct{ subject, body string }

var securityTemplates = func() map[string]map[string]securityTemplate {
	result := map[string]map[string]securityTemplate{}
	for key, translations := range readCatalogue().Mail {
		result[key] = map[string]securityTemplate{}
		for language, text := range translations {
			result[key][language] = securityTemplate{subject: text["subject"], body: text["body"]}
		}
	}
	return result
}()

func (s *state) notifySecurity(account user, kind, resetLink string) error {
	key := map[string]string{"PASSWORD_RESET": "account.password_reset.request", "PASSWORD_RESET_COMPLETE": "account.password_reset.completed", "LOGIN_IDENTIFIER_CHANGED": "account.login_identifier.changed"}[kind]
	translations, ok := securityTemplates[key]
	if !ok {
		return errors.New("unknown notification template")
	}
	template, ok := translations[account.PreferredLanguage]
	if !ok {
		template = translations["EN"]
	}
	body := template.body
	if kind == "PASSWORD_RESET" {
		body += "\n\n" + resetLink
	}
	return s.deliverMail(account.Email, template.subject, body)
}

func (s *state) deliverMail(to, subject, body string) error {
	if s.sendMail != nil {
		return s.sendMail(to, subject, body)
	}
	s.mu.Lock()
	defer s.mu.Unlock()
	_, err := queueMailLocked(s, "system", mailMessage{Sender: os.Getenv("MAIL_SENDER"), Recipients: []string{to}, Subject: subject, Text: body})
	return err
}
