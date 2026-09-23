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
	APPBaseURL      string
	HTTPAddr        string
	DatabaseURL     string
	LogLevel        string
	MetricsEnabled  bool
	MetricsName     string
	MetricsUsername string
	MetricsPassword string
}

type ConfigError struct {
	Input string
}

func (err *ConfigError) Error() string {
	return fmt.Sprintf("invalid runtime configuration: %s", err.Input)
}

func LoadConfig() (Config, error) {
	config := Config{
		APPBaseURL:      os.Getenv("APP_BASE_URL"),
		HTTPAddr:        os.Getenv("HTTP_ADDR"),
		DatabaseURL:     os.Getenv("DATABASE_URL"),
		LogLevel:        os.Getenv("LOG_LEVEL"),
		MetricsName:     os.Getenv("HTTP_METRICS_NAME"),
		MetricsUsername: os.Getenv("HTTP_METRICS_USERNAME"),
		MetricsPassword: os.Getenv("HTTP_METRICS_PASSWORD"),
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

	return config, nil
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
