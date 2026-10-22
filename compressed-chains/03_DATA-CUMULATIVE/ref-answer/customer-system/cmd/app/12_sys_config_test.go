package main

import (
	"strings"
	"testing"
)

func TestSYSConfigurationValidation(t *testing.T) {
	inputs := map[string]string{
		"APP_BASE_URL": "http://localhost:8080", "HTTP_ADDR": ":8080",
		"DATABASE_URL": "postgres://city311:city311@postgresql:5432/city311", "LOG_LEVEL": "info",
		"HTTP_METRICS": "true", "HTTP_METRICS_NAME": "city311", "HTTP_METRICS_USERNAME": "metrics",
		"HTTP_METRICS_PASSWORD": "metrics-secret", "SESSION_SECRET": "session-secret-at-least-32-characters",
		"SEED_STAFF_PASSWORD": "staff-secret", "MAIL_SMTP_ADDR": "mail:1025",
		"MAIL_SMTP_USERNAME": "city311", "MAIL_SMTP_PASSWORD": "mail-secret",
		"MAIL_SENDER": "city311@city.example", "OIDC_ISSUER_URL": "http://identity:8080/identity",
		"OIDC_CLIENT_ID": "city311-staff", "OIDC_CLIENT_SECRET": "identity-secret",
		"SAML_METADATA_URL": "http://identity:8080/saml/metadata", "SAML_ENTITY_ID": "city311",
	}
	for key, value := range inputs {
		t.Setenv(key, value)
	}
	if invalid := validateSYSConfig(); invalid != "" {
		t.Fatalf("valid configuration rejected: %s", invalid)
	}
	for _, origin := range []string{"http://localhost:8080", "http://localhost:8080/", "https://city.example/", "http://[::1]:8080/"} {
		t.Run("origin_"+origin, func(t *testing.T) {
			t.Setenv("APP_BASE_URL", origin)
			if invalid := validateSYSConfig(); invalid != "" {
				t.Fatalf("valid origin rejected: %s", invalid)
			}
			configuration, bad := loadFNDConfig()
			if len(bad) != 0 || configuration.BaseURL != strings.TrimSuffix(origin, "/") {
				t.Fatalf("origin was not accepted and normalized: base=%q invalid=%v", configuration.BaseURL, bad)
			}
		})
	}
	for _, origin := range []string{"http://city.example/path", "http://city.example//", "http://city.example/%2f", "http://city.example/?x=1", "http://city.example/?", "http://city.example/#fragment", "http://city.example/#"} {
		t.Run("non_origin_"+origin, func(t *testing.T) {
			t.Setenv("APP_BASE_URL", origin)
			if invalid := validateSYSConfig(); invalid != "APP_BASE_URL" {
				t.Fatalf("non-origin accepted by SYS validation: %q", invalid)
			}
			_, bad := loadFNDConfig()
			if len(bad) != 1 || bad[0] != "APP_BASE_URL" {
				t.Fatalf("non-origin accepted by inherited validation: %v", bad)
			}
		})
	}
	for _, sender := range []string{"city311@city.example", `"config probe"@city.example`, `"quoted\"local"@CITY.EXAMPLE`} {
		t.Run("valid_sender_"+sender, func(t *testing.T) {
			t.Setenv("MAIL_SENDER", sender)
			if invalid := validateSYSConfig(); invalid != "" {
				t.Fatalf("valid sender rejected: %s", invalid)
			}
		})
	}
	for _, sender := range []string{"city311@example.test", "a@city.example, b@city.example", "a@city.example\r\nBcc: b@city.example", `"unterminated@city.example`} {
		t.Run("invalid_sender_"+sender, func(t *testing.T) {
			t.Setenv("MAIL_SENDER", sender)
			if invalid := validateSYSConfig(); invalid != "MAIL_SENDER" {
				t.Fatalf("invalid sender accepted: %q", invalid)
			}
		})
	}
	for _, metadata := range []string{"http://identity:8080/metadata?tenant=city", "https://identity/metadata#document", "http://reader:password@identity:8080/metadata?tenant=city#document"} {
		t.Run("saml_metadata_"+metadata, func(t *testing.T) {
			t.Setenv("SAML_METADATA_URL", metadata)
			if invalid := validateSYSConfig(); invalid != "" {
				t.Fatalf("valid metadata URL rejected: %s", invalid)
			}
		})
	}
	for _, issuer := range []string{"http://identity:8080/issuer?tenant=city", "https://identity/issuer#document", "http://reader:password@identity:8080/issuer"} {
		t.Run("invalid_oidc_issuer_"+issuer, func(t *testing.T) {
			t.Setenv("OIDC_ISSUER_URL", issuer)
			if invalid := validateSYSConfig(); invalid != "OIDC_ISSUER_URL" {
				t.Fatalf("invalid issuer accepted: %q", invalid)
			}
		})
	}
	for _, tc := range []struct{ key, value string }{
		{"SESSION_SECRET", "short"}, {"SESSION_SECRET", strings.Repeat("密", 16)}, {"APP_BASE_URL", "http://:80"}, {"MAIL_SMTP_ADDR", ":25"}, {"HTTP_METRICS", "false"},
		{"MAIL_SENDER", "city311@example.test"}, {"OIDC_ISSUER_URL", "not-a-url"},
		{"SAML_METADATA_URL", "file:///metadata"}, {"DATABASE_URL", "sqlite:///tmp/test.db"},
	} {
		t.Run(tc.key, func(t *testing.T) {
			t.Setenv(tc.key, tc.value)
			if invalid := validateSYSConfig(); invalid != tc.key {
				t.Fatalf("invalid input %s reported as %q", tc.key, invalid)
			}
		})
	}
}
