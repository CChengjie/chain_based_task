package main

import (
	"net"
	"net/url"
	"os"
	"strconv"
	"strings"
	"unicode/utf8"
)

func validTCPAddress(value string) bool {
	host, port, err := net.SplitHostPort(value)
	if err != nil || strings.ContainsAny(host, " \t\r\n") {
		return false
	}
	n, err := strconv.Atoi(port)
	return err == nil && n >= 1 && n <= 65535
}

func validWebURL(value string, originOnly bool) bool {
	u, err := url.Parse(value)
	if err != nil || u.Hostname() == "" || (u.Scheme != "http" && u.Scheme != "https") || u.User != nil || u.RawQuery != "" || u.ForceQuery || strings.Contains(value, "#") {
		return false
	}
	return !originOnly || ((u.Path == "" || u.Path == "/") && u.RawPath == "")
}

func validSAMLMetadataURL(value string) bool {
	u, err := url.Parse(value)
	return err == nil && u.Hostname() != "" && (u.Scheme == "http" || u.Scheme == "https")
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
		{"SESSION_SECRET", func(v string) bool { return utf8.RuneCountInString(v) >= 32 }},
		{"SEED_STAFF_PASSWORD", func(v string) bool { return v != "" }},
		{"MAIL_SMTP_ADDR", func(v string) bool {
			host, _, err := net.SplitHostPort(v)
			return err == nil && host != "" && validTCPAddress(v)
		}},
		{"MAIL_SMTP_USERNAME", func(v string) bool { return v != "" }},
		{"MAIL_SMTP_PASSWORD", func(v string) bool { return v != "" }},
		{"MAIL_SENDER", func(v string) bool {
			address, err := mailEnvelopeAddress(v)
			return err == nil && strings.HasSuffix(strings.ToLower(address), "@city.example")
		}},
		{"OIDC_ISSUER_URL", func(v string) bool { return validWebURL(v, false) }},
		{"OIDC_CLIENT_ID", func(v string) bool { return v != "" }},
		{"OIDC_CLIENT_SECRET", func(v string) bool { return v != "" }},
		{"SAML_METADATA_URL", validSAMLMetadataURL},
		{"SAML_ENTITY_ID", func(v string) bool { return v != "" }},
	} {
		if !input.valid(os.Getenv(input.name)) {
			return input.name
		}
	}
	return ""
}
