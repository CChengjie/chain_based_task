package app

import (
	"bytes"
	"context"
	"crypto/tls"
	"crypto/x509"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"net/smtp"
	"net/url"
	"os"
	"sort"
	"strings"
	"time"

	"golang.org/x/net/html"
)

type mailInput struct {
	Recipients  []string `json:"recipients"`
	Subject     string   `json:"subject"`
	TextBody    string   `json:"text_body"`
	HTMLBody    *string  `json:"html_body"`
	TemplateKey *string  `json:"template_key"`
}

func sanitizeHTML(source string) string {
	root, err := html.Parse(strings.NewReader(source))
	if err != nil {
		return html.EscapeString(source)
	}
	allowedElements := map[string]bool{"p": true, "br": true, "strong": true, "em": true, "ul": true, "ol": true, "li": true, "a": true, "table": true, "thead": true, "tbody": true, "tr": true, "th": true, "td": true}
	allowedAttributes := map[string]bool{"href": true, "title": true, "colspan": true, "rowspan": true}
	var render func(*html.Node) string
	render = func(node *html.Node) string {
		switch node.Type {
		case html.TextNode:
			return html.EscapeString(node.Data)
		case html.ElementNode:
			children := ""
			for child := node.FirstChild; child != nil; child = child.NextSibling {
				children += render(child)
			}
			if !allowedElements[node.Data] {
				return children
			}
			attributes := []string{}
			for _, attribute := range node.Attr {
				if allowedAttributes[attribute.Key] {
					if attribute.Key == "href" {
						parsed, err := url.Parse(attribute.Val)
						if err != nil || (parsed.Scheme != "" && parsed.Scheme != "http" && parsed.Scheme != "https") {
							continue
						}
					}
					attributes = append(attributes, fmt.Sprintf(` %s="%s"`, attribute.Key, html.EscapeString(attribute.Val)))
				}
			}
			sort.Strings(attributes)
			if node.Data == "br" {
				return "<br" + strings.Join(attributes, "") + ">"
			}
			return "<" + node.Data + strings.Join(attributes, "") + ">" + children + "</" + node.Data + ">"
		default:
			result := ""
			for child := node.FirstChild; child != nil; child = child.NextSibling {
				result += render(child)
			}
			return result
		}
	}
	result := ""
	body := root
	for child := root.FirstChild; child != nil; child = child.NextSibling {
		if child.Type == html.ElementNode && child.Data == "html" {
			for nested := child.FirstChild; nested != nil; nested = nested.NextSibling {
				if nested.Type == html.ElementNode && nested.Data == "body" {
					body = nested
				}
			}
		}
	}
	for child := body.FirstChild; child != nil; child = child.NextSibling {
		result += render(child)
	}
	return result
}

func validateMail(input *mailInput) []fieldError {
	errors := []fieldError{}
	if len(input.Recipients) == 0 {
		errors = append(errors, fieldError{Field: "/recipients", Code: "REQUIRED"})
	} else {
		for _, recipient := range input.Recipients {
			if !validEmail(recipient) {
				errors = append(errors, fieldError{Field: "/recipients", Code: "INVALID_VALUE"})
				break
			}
		}
	}
	if strings.TrimSpace(input.Subject) == "" {
		errors = append(errors, fieldError{Field: "/subject", Code: "REQUIRED"})
	}
	if input.TextBody == "" {
		errors = append(errors, fieldError{Field: "/text_body", Code: "REQUIRED"})
	}
	return errors
}

func (server *service) mailPreview(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "service_agent", "supervisor", "department_manager", "platform_administrator"); !ok {
		return
	}
	var input mailInput
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if errors := validateMail(&input); len(errors) > 0 {
		writeValidationError(writer, errors...)
		return
	}
	if input.HTMLBody != nil {
		clean := sanitizeHTML(*input.HTMLBody)
		input.HTMLBody = &clean
	}
	writeJSON(writer, http.StatusOK, map[string]any{"subject": input.Subject, "sender": server.config.MailSender, "recipients": input.Recipients, "text_body": input.TextBody, "html_body": input.HTMLBody, "template_key": input.TemplateKey})
}

func (server *service) mailSend(writer http.ResponseWriter, request *http.Request) {
	actor, ok := server.requireRole(writer, request, "service_agent", "supervisor", "department_manager", "platform_administrator")
	if !ok {
		return
	}
	idempotencyKey := request.Header.Get("Idempotency-Key")
	if idempotencyKey == "" {
		writeValidationError(writer, fieldError{Field: "/headers/Idempotency-Key", Code: "REQUIRED"})
		return
	}
	var input mailInput
	if decodeJSON(request, &input) != nil {
		writeValidationError(writer, fieldError{Field: "", Code: "INVALID_FORMAT"})
		return
	}
	if errors := validateMail(&input); len(errors) > 0 {
		writeValidationError(writer, errors...)
		return
	}
	if input.HTMLBody != nil {
		clean := sanitizeHTML(*input.HTMLBody)
		input.HTMLBody = &clean
	}
	requestHash := hashRequest(input)
	key := idempotencyKey
	var delivery *Delivery
	conflict := false
	created := false
	_ = server.city.Update(request.Context(), func(state *CityState) error {
		if existingID := state.Idempotency[key]; existingID != "" {
			existing := state.Deliveries[existingID]
			if existing.ActorID != actor.ID || existing.RequestHash != requestHash {
				conflict = true
				return nil
			}
			copy := *existing
			delivery = &copy
			return nil
		}
		id := randomToken("mail_")
		item := &Delivery{ID: id, DeliveryKey: randomToken("delivery_"), ActorID: actor.ID, CorrelationID: requestIDFrom(request), RequestHash: requestHash, Recipients: input.Recipients, Subject: input.Subject, TextBody: input.TextBody, HTMLBody: input.HTMLBody, TemplateKey: input.TemplateKey, State: "PENDING"}
		state.Deliveries[id] = item
		state.Idempotency[key] = id
		state.addAudit(actor, "mail_delivery", id, "mail.send.accepted", requestIDFrom(request), map[string]any{}, map[string]any{"recipients": input.Recipients, "delivery_state": "PENDING"}, nil)
		copy := *item
		delivery = &copy
		created = true
		return nil
	})
	if conflict {
		writeJSON(writer, http.StatusConflict, map[string]any{"error": "IDEMPOTENCY_CONFLICT", "message": "The idempotency key was used for different content.", "retryable": false})
		return
	}
	if created {
		go server.deliverMail(delivery.ID)
	}
	writeJSON(writer, http.StatusAccepted, deliveryProjection(delivery))
}

func (server *service) mailRead(writer http.ResponseWriter, request *http.Request) {
	if _, ok := server.requireRole(writer, request, "service_agent", "supervisor", "department_manager", "platform_administrator"); !ok {
		return
	}
	var delivery *Delivery
	_ = server.city.Read(request.Context(), func(state *CityState) error {
		if item := state.Deliveries[request.PathValue("delivery_id")]; item != nil {
			copy := *item
			delivery = &copy
		}
		return nil
	})
	if delivery == nil {
		server.notFound(writer, "The mail delivery was not found.")
		return
	}
	writeJSON(writer, http.StatusOK, deliveryProjection(delivery))
}

func deliveryProjection(delivery *Delivery) map[string]any {
	result := map[string]any{
		"delivery_id":    delivery.ID,
		"delivery_key":   delivery.DeliveryKey,
		"recipients":     delivery.Recipients,
		"delivery_state": delivery.State,
		"attempts":       delivery.Attempts,
	}
	if delivery.TerminalOutcome != "" {
		result["terminal_outcome"] = delivery.TerminalOutcome
	}
	return result
}

func (server *service) deliverMail(id string) {
	delays := []time.Duration{0, time.Second, 5 * time.Second}
	var final string
	for attempt, delay := range delays {
		if delay > 0 {
			time.Sleep(delay)
		}
		var item *Delivery
		_ = server.city.Read(contextBackground(), func(state *CityState) error {
			if existing := state.Deliveries[id]; existing != nil {
				copy := *existing
				item = &copy
			}
			return nil
		})
		if item == nil {
			return
		}
		err := server.smtpSend(item)
		_ = server.city.Update(contextBackground(), func(state *CityState) error {
			current := state.Deliveries[id]
			if current == nil {
				return nil
			}
			current.Attempts = attempt + 1
			if err == nil {
				current.State = "ACCEPTED"
				current.TerminalOutcome = "accepted"
				final = "accepted"
			} else if permanentSMTP(err) {
				current.State = "FAILED"
				current.TerminalOutcome = "permanent_failure"
				final = "permanent_failure"
			} else if attempt == len(delays)-1 {
				current.State = "FAILED"
				current.TerminalOutcome = "retry_exhausted"
				final = "retry_exhausted"
			}
			if final != "" {
				actor := state.Accounts[current.ActorID]
				state.addAudit(actor, "mail_delivery", id, "mail.delivery."+final, current.CorrelationID, map[string]any{}, map[string]any{"delivery_state": current.State, "attempts": current.Attempts}, nil)
			}
			return nil
		})
		if final != "" {
			return
		}
	}
}

func contextBackground() context.Context { return context.Background() }

func permanentSMTP(err error) bool {
	text := err.Error()
	return strings.HasPrefix(text, "550") || strings.HasPrefix(text, "553")
}

func (server *service) smtpSend(delivery *Delivery) error {
	host, _, err := net.SplitHostPort(server.config.MailSMTPAddr)
	if err != nil {
		return err
	}
	networkConnection, err := net.DialTimeout("tcp", server.config.MailSMTPAddr, 5*time.Second)
	if err != nil {
		return err
	}
	connection, err := smtp.NewClient(networkConnection, host)
	if err != nil {
		_ = networkConnection.Close()
		return err
	}
	defer connection.Close()
	roots, err := x509.SystemCertPool()
	if err != nil || roots == nil {
		roots = x509.NewCertPool()
	}
	certificate, err := os.ReadFile("/city-runtime/mail.crt")
	if err != nil || !roots.AppendCertsFromPEM(certificate) {
		return fmt.Errorf("mail trust certificate unavailable")
	}
	if err = connection.StartTLS(&tls.Config{ServerName: host, RootCAs: roots, MinVersion: tls.VersionTLS12}); err != nil {
		return err
	}
	if err = connection.Auth(smtp.PlainAuth("", server.config.MailUsername, server.config.MailPassword, host)); err != nil {
		return err
	}
	if err = connection.Mail(server.config.MailSender); err != nil {
		return err
	}
	for _, recipient := range delivery.Recipients {
		if err = connection.Rcpt(recipient); err != nil {
			return err
		}
	}
	writer, err := connection.Data()
	if err != nil {
		return err
	}
	buffer := &bytes.Buffer{}
	subject := strings.NewReplacer("\r", "", "\n", "").Replace(delivery.Subject)
	fmt.Fprintf(buffer, "From: %s\r\nTo: %s\r\nSubject: %s\r\nMIME-Version: 1.0\r\n", server.config.MailSender, strings.Join(delivery.Recipients, ", "), subject)
	if delivery.HTMLBody == nil {
		fmt.Fprintf(buffer, "Content-Type: text/plain; charset=utf-8\r\n\r\n%s", delivery.TextBody)
	} else {
		boundary := "city311-boundary"
		fmt.Fprintf(buffer, "Content-Type: multipart/alternative; boundary=%s\r\n\r\n--%s\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n%s\r\n--%s\r\nContent-Type: text/html; charset=utf-8\r\n\r\n%s\r\n--%s--\r\n", boundary, boundary, delivery.TextBody, boundary, *delivery.HTMLBody, boundary)
	}
	if _, err = writer.Write(buffer.Bytes()); err != nil {
		_ = writer.Close()
		return err
	}
	return writer.Close()
}

func (server *service) sendSecurityMail(account *Account, templateKey, extra, correlationID string) {
	catalogueBytes, _ := sysData.ReadFile("sysdata/translation-catalogue.json")
	var catalogue struct {
		Mail map[string]map[string]struct {
			Subject string `json:"subject"`
			Body    string `json:"body"`
		} `json:"mail"`
	}
	_ = json.Unmarshal(catalogueBytes, &catalogue)
	language := account.PreferredLanguage
	template, ok := catalogue.Mail[templateKey][language]
	if !ok {
		template = catalogue.Mail[templateKey]["EN"]
	}
	if extra != "" {
		template.Body += "\n\n" + extra
	}
	delivery := &Delivery{ID: randomToken("mail_"), DeliveryKey: randomToken("delivery_"), CorrelationID: correlationID, Recipients: []string{account.Email}, Subject: template.Subject, TextBody: template.Body, State: "PENDING", TemplateKey: &templateKey}
	_ = server.city.Update(contextBackground(), func(state *CityState) error {
		state.Deliveries[delivery.ID] = delivery
		state.addAudit(nil, "mail_delivery", delivery.ID, "mail.send.accepted", correlationID, map[string]any{}, map[string]any{"recipients": delivery.Recipients, "delivery_state": "PENDING"}, nil)
		return nil
	})
	server.deliverMail(delivery.ID)
}
