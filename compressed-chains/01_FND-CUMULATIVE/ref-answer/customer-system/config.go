package main

import (
	"encoding/json"
	"io"
	"net"
	"net/url"
	"strconv"
	"strings"
)

var activeInputs = []string{"APP_BASE_URL", "HTTP_ADDR", "DATABASE_URL", "LOG_LEVEL", "HTTP_METRICS", "HTTP_METRICS_NAME", "HTTP_METRICS_USERNAME", "HTTP_METRICS_PASSWORD"}

type config struct {
	BaseURL, Addr, DatabaseURL, Level, Service, Username, Password string
}

func validPort(value string) bool {
	if value == "" || strings.Trim(value, "0123456789") != "" {
		return false
	}
	port, err := strconv.Atoi(value)
	return err == nil && port >= 1 && port <= 65535
}

func validHost(host string) bool {
	if net.ParseIP(host) != nil {
		return true
	}
	if host == "" || len(host) > 253 {
		return false
	}
	for _, label := range strings.Split(strings.TrimSuffix(host, "."), ".") {
		if label == "" || len(label) > 63 || label[0] == '-' || label[len(label)-1] == '-' {
			return false
		}
		for _, char := range label {
			if !(char >= 'a' && char <= 'z' || char >= 'A' && char <= 'Z' || char >= '0' && char <= '9' || char == '-') {
				return false
			}
		}
	}
	return true
}

func validURL(value string, database bool) bool {
	parsed, err := url.Parse(value)
	if err != nil || parsed.Opaque != "" || !validHost(parsed.Hostname()) || parsed.Fragment != "" || strings.Contains(value, "#") {
		return false
	}
	if parsed.Port() != "" && !validPort(parsed.Port()) {
		return false
	}
	if strings.HasSuffix(parsed.Host, ":") {
		return false
	}
	if database {
		return (parsed.Scheme == "postgres" || parsed.Scheme == "postgresql") && strings.TrimPrefix(parsed.Path, "/") != "" && !strings.Contains(strings.TrimPrefix(parsed.Path, "/"), "/")
	}
	return (parsed.Scheme == "http" || parsed.Scheme == "https") && parsed.User == nil && parsed.Path == "" && parsed.RawQuery == "" && !parsed.ForceQuery
}

func readConfig(getenv func(string) string, output io.Writer) (config, bool) {
	values := make(map[string]string)
	valid := true
	for _, name := range activeInputs {
		value := getenv(name)
		values[name] = value
		accepted := strings.TrimSpace(value) != ""
		switch name {
		case "APP_BASE_URL":
			accepted = accepted && validURL(value, false)
		case "DATABASE_URL":
			accepted = accepted && validURL(value, true)
		case "HTTP_ADDR":
			host, port, err := net.SplitHostPort(value)
			accepted = accepted && err == nil && validPort(port) && (host == "" || validHost(host))
		case "LOG_LEVEL":
			accepted = value == "debug" || value == "info" || value == "warn" || value == "error"
		case "HTTP_METRICS":
			accepted = value == "true"
		}
		if !accepted {
			valid = false
			json.NewEncoder(output).Encode(map[string]string{"level": "error", "component": "bootstrap", "event": "config_invalid", "input": name})
		}
	}
	return config{values["APP_BASE_URL"], values["HTTP_ADDR"], values["DATABASE_URL"], values["LOG_LEVEL"], values["HTTP_METRICS_NAME"], values["HTTP_METRICS_USERNAME"], values["HTTP_METRICS_PASSWORD"]}, valid
}
