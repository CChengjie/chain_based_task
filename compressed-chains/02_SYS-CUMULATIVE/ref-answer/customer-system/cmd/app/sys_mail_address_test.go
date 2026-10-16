package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/mail"
	"net/url"
	"os"
	"strings"
	"testing"
	"time"
)

func TestMailQuotedAddressAccepted(t *testing.T) {
	sender := `"config probe"@city.example`
	t.Setenv("MAIL_SENDER", sender)
	request := httptest.NewRequest("POST", "/api/v1/staff/mail", strings.NewReader(`{"recipients":["recipient@resident.example"],"subject":"Quoted sender","text_body":"Delivered"}`))
	message, ok := parseMailMessage(request)
	if !ok || message.Sender != sender {
		t.Fatalf("valid quoted sender was rejected: ok=%v sender=%q", ok, message.Sender)
	}
	for _, address := range []string{sender, `"recipient name"@resident.example`, "City Sender <sender@city.example>"} {
		if !validMailAddress(address) {
			t.Errorf("valid mailbox rejected: %q", address)
		}
	}
	for _, address := range []string{"", "a@city.example, b@city.example", "a@city.example\r\nBcc: b@city.example", `"unterminated@city.example`} {
		if validMailAddress(address) {
			t.Errorf("invalid mailbox accepted: %q", address)
		}
	}
}

func TestMailEnvelopeAddress(t *testing.T) {
	for _, test := range []struct{ input, envelope string }{
		{`"config probe"@city.example`, `"config probe"@city.example`},
		{`City Sender <"config probe"@city.example>`, `"config probe"@city.example`},
		{`"quoted\"local"@city.example`, `"quoted\"local"@city.example`},
		{"recipient@resident.example", "recipient@resident.example"},
	} {
		envelope, err := mailEnvelopeAddress(test.input)
		if err != nil || envelope != test.envelope {
			t.Errorf("mailbox %q: envelope=%q err=%v", test.input, envelope, err)
		}
	}
}

func TestMailQuotedSenderSMTPIntegration(t *testing.T) {
	endpoint := os.Getenv("SYS_MAIL_TEST_OBSERVER")
	if endpoint == "" {
		t.Skip("requires isolated City Mailpit; see DELIVERY-NOTES.md")
	}
	client := &http.Client{Timeout: 2 * time.Second}
	for _, sender := range []string{`"config probe"@city.example`, `City Sender <"config probe"@city.example>`, `"quoted\"local"@city.example`} {
		t.Run(sender, func(t *testing.T) {
			t.Setenv("MAIL_SENDER", sender)
			token, err := newSessionToken()
			if err != nil {
				t.Fatal(err)
			}
			recipient := "mail-quoted-" + token + "@resident.example"
			request := httptest.NewRequest("POST", "/api/v1/staff/mail", strings.NewReader(`{"recipients":["`+recipient+`"],"subject":"Quoted sender","text_body":"Actual TLS delivery"}`))
			message, ok := parseMailMessage(request)
			if !ok {
				t.Fatal("quoted sender rejected by mail request validation")
			}
			if err := sendMailMessage(context.Background(), message, token); err != nil {
				t.Fatal(err)
			}
			var found struct{ Messages []struct{ ID string } }
			deadline := time.Now().Add(5 * time.Second)
			for time.Now().Before(deadline) {
				response, err := client.Get(endpoint + "/api/v1/search?query=" + url.QueryEscape("to:"+recipient))
				if err != nil {
					t.Fatal(err)
				}
				err = json.NewDecoder(response.Body).Decode(&found)
				response.Body.Close()
				if err != nil {
					t.Fatal(err)
				}
				if len(found.Messages) == 1 {
					break
				}
				time.Sleep(100 * time.Millisecond)
			}
			if len(found.Messages) != 1 {
				t.Fatal("expected exactly one SMTP delivery")
			}
			response, err := client.Get(endpoint + "/api/v1/message/" + found.Messages[0].ID)
			if err != nil {
				t.Fatal(err)
			}
			var stored struct {
				From       struct{ Address string }
				ReturnPath string
			}
			err = json.NewDecoder(response.Body).Decode(&stored)
			response.Body.Close()
			if err != nil {
				t.Fatal(err)
			}
			expected, err := mail.ParseAddress(sender)
			if err != nil {
				t.Fatal(err)
			}
			envelope, err := mail.ParseAddress(stored.ReturnPath)
			if err != nil || envelope.Address != expected.Address || stored.From.Address != expected.Address {
				t.Fatalf("SMTP envelope/header sender changed: envelope=%q header=%q", stored.ReturnPath, stored.From.Address)
			}
			response, err = client.Get(endpoint + "/api/v1/message/" + found.Messages[0].ID + "/raw")
			if err != nil {
				t.Fatal(err)
			}
			wire, err := mail.ReadMessage(response.Body)
			response.Body.Close()
			if err != nil {
				t.Fatal(err)
			}
			if wire.Header.Get("From") != sender {
				t.Fatalf("configured sender not retained in From: %q", wire.Header.Get("From"))
			}
		})
	}
}
