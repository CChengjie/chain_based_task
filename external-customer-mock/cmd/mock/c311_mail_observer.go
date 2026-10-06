package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/mail"
	"net/url"
	"os"
	"strings"
	"time"
)

// This observer is a read-through of actual SMTP-captured Mailpit data. It never
// accepts or sends mail and has no access to candidate stores or sessions.
func registerC311MailObserver(s *state, mux *http.ServeMux) {
	mux.HandleFunc("/api/v1/messages", func(w http.ResponseWriter, r *http.Request) {
		if !requireControl(w, r) || !requireMethod(w, r, http.MethodGet) {
			return
		}
		recipient := r.URL.Query().Get("recipient")
		parsed, err := mail.ParseAddress(recipient)
		if err != nil || parsed.Address != recipient || len(r.URL.Query()["recipient"]) != 1 {
			errorOut(w, 422, "VALIDATION_ERROR", "one exact recipient required", false)
			return
		}
		base := strings.TrimRight(os.Getenv("C311_MAILPIT_BASE_URL"), "/")
		u, err := url.Parse(base)
		if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil {
			errorOut(w, 503, "OBSERVER_UNAVAILABLE", "owned SMTP capture origin absent", true)
			return
		}
		client := &http.Client{Timeout: 3 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
		get := func(path string) ([]byte, error) {
			req, e := http.NewRequestWithContext(r.Context(), "GET", base+path, nil)
			if e != nil {
				return nil, e
			}
			resp, e := client.Do(req)
			if e != nil {
				return nil, e
			}
			defer resp.Body.Close()
			if resp.StatusCode != 200 {
				return nil, fmt.Errorf("capture response %d", resp.StatusCode)
			}
			raw, e := io.ReadAll(io.LimitReader(resp.Body, 4<<20+1))
			if e != nil || len(raw) > 4<<20 {
				return nil, fmt.Errorf("capture response exceeds bound")
			}
			return raw, nil
		}
		raw, err := get("/api/v1/search?query=" + url.QueryEscape("to:"+recipient) + "&limit=100")
		var search struct {
			Messages []map[string]any `json:"messages"`
		}
		if err != nil || json.Unmarshal(raw, &search) != nil {
			errorOut(w, 503, "OBSERVER_UNAVAILABLE", "actual SMTP capture cannot be read", true)
			return
		}
		items := []map[string]any{}
		for _, item := range search.Messages {
			id, _ := item["ID"].(string)
			if id == "" {
				errorOut(w, 502, "INVALID_CAPTURE", "actual capture ID absent", false)
				return
			}
			raw, err = get("/api/v1/message/" + url.PathEscape(id))
			var details map[string]any
			if err != nil || json.Unmarshal(raw, &details) != nil {
				errorOut(w, 503, "OBSERVER_UNAVAILABLE", "actual SMTP message cannot be read", true)
				return
			}
			raw, err = get("/api/v1/message/" + url.PathEscape(id) + "/raw")
			if err != nil {
				errorOut(w, 503, "OBSERVER_UNAVAILABLE", "actual SMTP MIME cannot be read", true)
				return
			}
			message, err := mail.ReadMessage(bytes.NewReader(raw))
			if err != nil {
				errorOut(w, 502, "INVALID_CAPTURE", "actual SMTP MIME is invalid", false)
				return
			}
			key := message.Header.Get("X-City311-Delivery-Key")
			if key == "" {
				continue
			} // unrelated inbound mail is not CRM mail behavior
			from, _ := details["From"].(map[string]any)
			sender, _ := from["Address"].(string)
			subject, _ := details["Subject"].(string)
			text, _ := details["Text"].(string)
			html, _ := details["HTML"].(string)
			recipients := []string{}
			if rows, ok := details["To"].([]any); ok {
				for _, value := range rows {
					if row, ok := value.(map[string]any); ok {
						if email, ok := row["Address"].(string); ok {
							recipients = append(recipients, email)
						}
					}
				}
			}
			accepted, _ := item["Created"].(string)
			if sender == "" || subject == "" || len(recipients) == 0 || accepted == "" {
				errorOut(w, 502, "INVALID_CAPTURE", "actual SMTP metadata absent", false)
				return
			}
			attachments := []map[string]any{}
			if rows, ok := details["Attachments"].([]any); ok {
				for _, value := range rows {
					if row, ok := value.(map[string]any); ok {
						attachments = append(attachments, map[string]any{"filename": row["FileName"], "media_type": row["ContentType"], "size_bytes": row["Size"]})
					}
				}
			}
			items = append(items, map[string]any{"message_id": id, "delivery_key": key, "subject": subject, "sender": sender, "recipients": recipients, "text": text, "html": html, "attachments": attachments, "accepted_at": accepted})
		}
		jsonOut(w, 200, map[string]any{"items": items})
	})
}
