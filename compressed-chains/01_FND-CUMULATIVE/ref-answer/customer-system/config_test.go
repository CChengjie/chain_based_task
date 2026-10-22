package main

import (
	"bytes"
	"context"
	"encoding/json"
	"strings"
	"testing"
	"time"
)

func validEnvironment() map[string]string {
	return map[string]string{"APP_BASE_URL": "http://127.0.0.1:18080", "HTTP_ADDR": ":8080", "DATABASE_URL": "postgres://tester:secret@postgresql:5432/test?sslmode=disable", "LOG_LEVEL": "info", "HTTP_METRICS": "true", "HTTP_METRICS_NAME": "test-service", "HTTP_METRICS_USERNAME": "metric-user", "HTTP_METRICS_PASSWORD": "metric-secret"}
}

func TestConfiguration(t *testing.T) {
	for _, name := range activeInputs {
		for _, missing := range []bool{true, false} {
			t.Run(name+map[bool]string{true: "/missing", false: "/empty"}[missing], func(t *testing.T) {
				environment := validEnvironment()
				if missing {
					delete(environment, name)
				} else {
					environment[name] = ""
				}
				var output bytes.Buffer
				_, valid := readConfig(func(key string) string { return environment[key] }, &output)
				if valid {
					t.Fatal("invalid configuration accepted")
				}
				var diagnostic map[string]string
				if err := json.Unmarshal(output.Bytes(), &diagnostic); err != nil {
					t.Fatal(err)
				}
				if len(diagnostic) != 4 || diagnostic["level"] != "error" || diagnostic["component"] != "bootstrap" || diagnostic["event"] != "config_invalid" || diagnostic["input"] != name {
					t.Fatalf("incorrect diagnostic: %v", diagnostic)
				}
				for _, secret := range []string{"secret", "metric-user", "postgres://"} {
					if strings.Contains(output.String(), secret) {
						t.Fatal("secret leaked")
					}
				}
			})
		}
	}
	cases := map[string][]string{
		"APP_BASE_URL": {"/relative", "ftp://host", "http://", "http://user:secret@host", "http://host/path", "http://host/", "http://host?x=y", "http://host?", "http://host#x", "http://host#", "http://host:0", "http://host:65536", "http://host:", "http://bad host", "http://host:abc"},
		"HTTP_ADDR":    {"8080", ":0", ":65536", ":-1", ":+1", ":abc", "bad host:8080", "localhost:", "[::1]:0"},
		"DATABASE_URL": {"http://host/db", "postgres:///db", "postgres://host", "postgres://host/", "postgres://host:0/db", "postgres://host:65536/db", "postgres://host/db#fragment"},
		"LOG_LEVEL":    {"INFO", "trace", " info"}, "HTTP_METRICS": {"false", "TRUE", "1", "yes"},
		"HTTP_METRICS_NAME": {" ", "\t"}, "HTTP_METRICS_USERNAME": {" "}, "HTTP_METRICS_PASSWORD": {" "},
	}
	for name, values := range cases {
		for _, value := range values {
			t.Run(name+"/"+value, func(t *testing.T) {
				environment := validEnvironment()
				environment[name] = value
				var output bytes.Buffer
				if _, valid := readConfig(func(key string) string { return environment[key] }, &output); valid {
					t.Fatal("malformed value accepted")
				}
			})
		}
	}
	accepted := map[string][]string{
		"APP_BASE_URL": {"https://example.org", "http://[::1]:65535", "http://localhost:1"},
		"HTTP_ADDR":    {":1", ":65535", "127.0.0.1:8080", "[::1]:8080", "localhost:8080"},
		"DATABASE_URL": {"postgresql://localhost/db", "postgres://user:pass@[::1]:5432/db?sslmode=disable"},
		"LOG_LEVEL":    {"debug", "warn", "error"},
	}
	for name, values := range accepted {
		for _, value := range values {
			environment := validEnvironment()
			environment[name] = value
			if _, valid := readConfig(func(key string) string { return environment[key] }, &bytes.Buffer{}); !valid {
				t.Errorf("rejected valid %s %q", name, value)
			}
		}
	}
	environment := validEnvironment()
	environment["SMTP_HOST"] = "%%%"
	environment["OIDC_URL"] = "bad"
	if _, valid := readConfig(func(key string) string { return environment[key] }, &bytes.Buffer{}); !valid {
		t.Fatal("future inputs affect startup")
	}
}

func TestVersionBypassesConfiguration(t *testing.T) {
	var output bytes.Buffer
	exit := run(context.Background(), []string{"version"}, func(string) string { t.Fatal("version read environment"); return "" }, &output)
	if exit != 0 || output.String() != buildVersion+"\n" {
		t.Fatal("version identity or newline incorrect")
	}
}

func TestAllInvalidInputsDiagnosedBeforeListening(t *testing.T) {
	var output bytes.Buffer
	if run(context.Background(), nil, func(string) string { return "" }, &output) == 0 {
		t.Fatal("invalid startup succeeded")
	}
	if strings.Count(output.String(), "config_invalid") != 8 {
		t.Fatal("not all inputs validated")
	}
}

func TestValidDatabaseURLDriverFailureIsUnavailable(t *testing.T) {
	connection := "postgres://localhost/database?client_encoding=LATIN1"
	if !validURL(connection, true) {
		t.Fatal("URL is syntactically valid")
	}
	storage, err := openStore(connection)
	if err != nil {
		t.Fatalf("driver configuration must not terminate valid startup: %v", err)
	}
	defer storage.db.Close()
	ctx, cancel := context.WithTimeout(context.Background(), time.Second)
	defer cancel()
	storage.ready.Store(true)
	if storage.healthy(ctx) {
		t.Fatal("unusable driver configuration reported healthy")
	}
}
