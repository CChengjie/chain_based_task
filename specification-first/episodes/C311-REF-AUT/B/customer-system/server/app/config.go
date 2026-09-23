package app

import (
	"fmt"
	"net"
	"net/url"
	"os"
	"strconv"
	"strings"
)

type Config struct {
	APPBaseURL       string
	HTTPAddr         string
	DatabaseURL      string
	LogLevel         string
	MetricsEnabled   bool
	MetricsName      string
	MetricsUsername  string
	MetricsPassword  string
	SessionSecret    string
	SeedPassword     string
	MailSMTPAddr     string
	MailUsername     string
	MailPassword     string
	MailSender       string
	OIDCIssuerURL    string
	OIDCClientID     string
	OIDCClientSecret string
	SAMLMetadataURL  string
	SAMLEntityID     string
	// Provision 3.1 adds these three active inputs.
	GatewaySinkSecret     string
	OAuthAudience         string
	ExportPageSizeDefault int
	// Work order CMP provision 3.1 adds these two active inputs.
	AttachmentStorePath string
	AttachmentMaxBytes  int64
}

type ConfigError struct {
	Input string
}

func (err *ConfigError) Error() string {
	return fmt.Sprintf("invalid runtime configuration: %s", err.Input)
}

func LoadConfig() (Config, error) {
	config := Config{
		APPBaseURL:        os.Getenv("APP_BASE_URL"),
		HTTPAddr:          os.Getenv("HTTP_ADDR"),
		DatabaseURL:       os.Getenv("DATABASE_URL"),
		LogLevel:          os.Getenv("LOG_LEVEL"),
		MetricsName:       os.Getenv("HTTP_METRICS_NAME"),
		MetricsUsername:   os.Getenv("HTTP_METRICS_USERNAME"),
		MetricsPassword:   os.Getenv("HTTP_METRICS_PASSWORD"),
		SessionSecret:     os.Getenv("SESSION_SECRET"),
		SeedPassword:      os.Getenv("SEED_STAFF_PASSWORD"),
		MailSMTPAddr:      os.Getenv("MAIL_SMTP_ADDR"),
		MailUsername:      os.Getenv("MAIL_SMTP_USERNAME"),
		MailPassword:      os.Getenv("MAIL_SMTP_PASSWORD"),
		MailSender:        os.Getenv("MAIL_SENDER"),
		OIDCIssuerURL:     os.Getenv("OIDC_ISSUER_URL"),
		OIDCClientID:      os.Getenv("OIDC_CLIENT_ID"),
		OIDCClientSecret:  os.Getenv("OIDC_CLIENT_SECRET"),
		SAMLMetadataURL:   os.Getenv("SAML_METADATA_URL"),
		SAMLEntityID:      os.Getenv("SAML_ENTITY_ID"),
		GatewaySinkSecret: os.Getenv("GATEWAY_SINK_SECRET"),
		OAuthAudience:     os.Getenv("OAUTH_AUDIENCE"),
	}

	if !validOrigin(config.APPBaseURL) {
		return Config{}, &ConfigError{Input: "APP_BASE_URL"}
	}
	if !validListenAddress(config.HTTPAddr) {
		return Config{}, &ConfigError{Input: "HTTP_ADDR"}
	}
	if !validDatabaseURL(config.DatabaseURL) {
		return Config{}, &ConfigError{Input: "DATABASE_URL"}
	}
	if !validLogLevel(config.LogLevel) {
		return Config{}, &ConfigError{Input: "LOG_LEVEL"}
	}

	metricsEnabled, err := strconv.ParseBool(os.Getenv("HTTP_METRICS"))
	if err != nil || !metricsEnabled {
		return Config{}, &ConfigError{Input: "HTTP_METRICS"}
	}
	config.MetricsEnabled = metricsEnabled
	if strings.TrimSpace(config.MetricsName) == "" {
		return Config{}, &ConfigError{Input: "HTTP_METRICS_NAME"}
	}
	if config.MetricsUsername == "" {
		return Config{}, &ConfigError{Input: "HTTP_METRICS_USERNAME"}
	}
	if config.MetricsPassword == "" {
		return Config{}, &ConfigError{Input: "HTTP_METRICS_PASSWORD"}
	}
	checks := []struct {
		name string
		ok   bool
	}{
		{"SESSION_SECRET", len(config.SessionSecret) >= 32},
		{"SEED_STAFF_PASSWORD", config.SeedPassword != ""},
		{"MAIL_SMTP_ADDR", validListenAddress(config.MailSMTPAddr)},
		{"MAIL_SMTP_USERNAME", config.MailUsername != ""},
		{"MAIL_SMTP_PASSWORD", config.MailPassword != ""},
		{"MAIL_SENDER", validCityMail(config.MailSender)},
		{"OIDC_ISSUER_URL", validHTTPURL(config.OIDCIssuerURL)},
		{"OIDC_CLIENT_ID", config.OIDCClientID != ""},
		{"OIDC_CLIENT_SECRET", config.OIDCClientSecret != ""},
		{"SAML_METADATA_URL", validHTTPURL(config.SAMLMetadataURL)},
		{"SAML_ENTITY_ID", config.SAMLEntityID != ""},
		// Provision 3.1: a sink signing secret of at least 32 characters, and a non-empty audience.
		{"GATEWAY_SINK_SECRET", len(config.GatewaySinkSecret) >= 32},
		{"OAUTH_AUDIENCE", strings.TrimSpace(config.OAuthAudience) != ""},
	}
	for _, check := range checks {
		if !check.ok {
			return Config{}, &ConfigError{Input: check.name}
		}
	}

	// Provision 3.1: an integer between 1 and 100. Provisions 3.2 and 3.3 make this a startup
	// failure rather than a defaulted value, because the input is active.
	pageSize, err := strconv.Atoi(os.Getenv("EXPORT_PAGE_SIZE_DEFAULT"))
	if err != nil || pageSize < 1 || pageSize > 100 {
		return Config{}, &ConfigError{Input: "EXPORT_PAGE_SIZE_DEFAULT"}
	}
	config.ExportPageSizeDefault = pageSize

	// CMP 3.1: an absolute path, and an integer between 1 and 26214400.
	storePath := os.Getenv("ATTACHMENT_STORE_PATH")
	if storePath == "" || !strings.HasPrefix(storePath, "/") || strings.Contains(storePath, "\x00") {
		return Config{}, &ConfigError{Input: "ATTACHMENT_STORE_PATH"}
	}
	config.AttachmentStorePath = storePath
	maxBytes, err := strconv.ParseInt(os.Getenv("ATTACHMENT_MAX_BYTES"), 10, 64)
	if err != nil || maxBytes < 1 || maxBytes > 26214400 {
		return Config{}, &ConfigError{Input: "ATTACHMENT_MAX_BYTES"}
	}
	config.AttachmentMaxBytes = maxBytes

	return config, nil
}

func validHTTPURL(value string) bool {
	parsed, err := url.Parse(value)
	return err == nil && (parsed.Scheme == "http" || parsed.Scheme == "https") && parsed.Host != "" && parsed.User == nil
}

func validCityMail(value string) bool {
	parts := strings.Split(value, "@")
	return len(parts) == 2 && parts[0] != "" && strings.EqualFold(parts[1], "city.example")
}

func validOrigin(value string) bool {
	parsed, err := url.Parse(value)
	if err != nil || (parsed.Scheme != "http" && parsed.Scheme != "https") || parsed.Host == "" || parsed.User != nil {
		return false
	}
	return (parsed.Path == "" || parsed.Path == "/") && parsed.RawQuery == "" && parsed.Fragment == ""
}

func validListenAddress(value string) bool {
	_, port, err := net.SplitHostPort(value)
	if err != nil {
		return false
	}
	number, err := strconv.Atoi(port)
	return err == nil && number > 0 && number <= 65535
}

func validDatabaseURL(value string) bool {
	parsed, err := url.Parse(value)
	if err != nil || (parsed.Scheme != "postgres" && parsed.Scheme != "postgresql") || parsed.Host == "" {
		return false
	}
	return strings.Trim(parsed.Path, "/") != ""
}

func validLogLevel(value string) bool {
	switch value {
	case "debug", "info", "warn", "error":
		return true
	default:
		return false
	}
}
