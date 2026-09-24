package main

import "testing"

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
	for _, tc := range []struct{ key, value string }{
		{"SESSION_SECRET", "short"}, {"HTTP_METRICS", "false"},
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
