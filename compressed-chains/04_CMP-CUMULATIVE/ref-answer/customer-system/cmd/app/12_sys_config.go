package main

import (
	"net"
	"net/mail"
	"net/url"
	"os"
	"strconv"
	"strings"
)

func validTCPAddress(value string) bool {
	_, port, err := net.SplitHostPort(value)
	if err != nil {
		return false
	}
	n, err := strconv.Atoi(port)
	return err == nil && n >= 1 && n <= 65535
}

func validWebURL(value string, originOnly bool) bool {
	u, err := url.Parse(value)
	if err != nil || u.Host == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.RawQuery != "" || u.Fragment != "" {
		return false
	}
	return !originOnly || u.Path == "" || u.Path == "/"
}

// Work-order 4.1-4.4: every active input is validated before the HTTP listener opens.
func validateSYSConfig() string {
	for _, input := range []struct {
		name  string
		valid func(string) bool
	}{
		{"APP_BASE_URL", func(v string) bool { return validWebURL(v, true) }},
		{"HTTP_ADDR", validTCPAddress},
		{"DATABASE_URL", func(v string) bool {
			u, err := url.Parse(v)
			return err == nil && (u.Scheme == "postgres" || u.Scheme == "postgresql") && u.Host != "" && strings.Trim(u.Path, "/") != ""
		}},
		{"LOG_LEVEL", func(v string) bool { return v == "debug" || v == "info" || v == "warn" || v == "error" }},
		{"HTTP_METRICS", func(v string) bool { return v == "true" }},
		{"HTTP_METRICS_NAME", func(v string) bool { return v != "" }},
		{"HTTP_METRICS_USERNAME", func(v string) bool { return v != "" }},
		{"HTTP_METRICS_PASSWORD", func(v string) bool { return v != "" }},
		{"SESSION_SECRET", func(v string) bool { return len(v) >= 32 }},
		{"SEED_STAFF_PASSWORD", func(v string) bool { return v != "" }},
		{"MAIL_SMTP_ADDR", validTCPAddress},
		{"MAIL_SMTP_USERNAME", func(v string) bool { return v != "" }},
		{"MAIL_SMTP_PASSWORD", func(v string) bool { return v != "" }},
		{"MAIL_SENDER", func(v string) bool {
			a, err := mail.ParseAddress(v)
			return err == nil && a.Address == v && strings.HasSuffix(strings.ToLower(v), "@city.example")
		}},
		{"OIDC_ISSUER_URL", func(v string) bool { return validWebURL(v, false) }},
		{"OIDC_CLIENT_ID", func(v string) bool { return v != "" }},
		{"OIDC_CLIENT_SECRET", func(v string) bool { return v != "" }},
		{"SAML_METADATA_URL", func(v string) bool { return validWebURL(v, false) }},
		{"SAML_ENTITY_ID", func(v string) bool { return v != "" }},
	} {
		if !input.valid(os.Getenv(input.name)) {
			return input.name
		}
	}
	return ""
}
